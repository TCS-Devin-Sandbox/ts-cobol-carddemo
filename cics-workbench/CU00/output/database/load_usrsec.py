"""Transform 80-byte USRSEC records (CSUSR01Y) to COPY rows and print validation hashes.

Usage: load_usrsec.py copy|hash [EXTRACT]
EXTRACT is a REPRO'd USRSEC flat file already converted to text (one 80-byte record per line,
or fixed-block 80 with no line breaks);
without it the DUSRSECJ seed records are used.
"""
import csv, hashlib, re, sys
from pathlib import Path
if len(sys.argv) > 2:
    text = Path(sys.argv[2]).read_text()
    lines = re.split("\n|\x85", text)  # LF, or NEL from EBCDIC 0x15 via cp037
    if any(len(l.rstrip("\r")) > 80 for l in lines):  # FB80 without record delimiters: slice raw bytes
        flat = text[:-1] if text.endswith(("\n", "\x85")) and len(text) % 80 == 1 else text
        lines = [flat[i:i + 80] for i in range(0, len(flat), 80)]
    else:
        lines = [l.rstrip("\r") for l in lines]
    recs = [l.ljust(80)[:80] for l in lines if l.strip()]
else:
    jcl = Path(__file__).resolve().parents[4] / "app/jcl/DUSRSECJ.jcl"
    recs = [l.ljust(80)[:80] for l in jcl.read_text().splitlines() if re.match(r"^(ADMIN|USER)\d", l)]
rows = [(r[0:8], r[8:28].rstrip(), r[28:48].rstrip(), r[48:56].rstrip(), r[56:57]) for r in recs]
mode = sys.argv[1] if len(sys.argv) > 1 else "copy"
if mode == "copy":
    w = csv.writer(sys.stdout, lineterminator="\n", quoting=csv.QUOTE_ALL)  # quoted: "" is empty, not NULL; backslashes literal
    for uid, fn, ln, pwd, ut in rows:   # password hashed in-DB with pgcrypto bcrypt
        w.writerow((uid, fn, ln, pwd, ut))
else:
    canon = "".join(f"{u.rstrip()}|{f}|{l}|{t}\n" for u, f, l, _, t in sorted(rows))
    print(len(rows), hashlib.md5(canon.encode()).hexdigest())
