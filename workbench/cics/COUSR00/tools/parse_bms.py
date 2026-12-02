"""Parse a BMS mapset into a field inventory (deterministic, stdlib only)."""
import json, re, sys

def logical_lines(path):
    buf = ""
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.rstrip("\n")
        if line.startswith("*"):
            continue
        body = line[:71]
        cont = len(line) > 71 and line[71] not in " "
        seg = body if cont else body.rstrip()
        buf += seg[15:] if buf else seg
        if not cont:
            if buf.strip():
                yield buf
            buf = ""

def parse(path):
    fields, maps, mapset = [], [], None
    for ll in logical_lines(path):
        m = re.match(r"^(\S*)\s+(DFHMSD|DFHMDI|DFHMDF)\s+(.*)$", ll)
        if not m:
            continue
        label, macro, ops = m.groups()
        attrs = {}
        for k, v in re.findall(r"(\w+)=('(?:[^']|'')*'|\([^)]*\)|[^,\s]+)", ops):
            attrs[k] = v.strip("'").replace("''", "'") if v.startswith("'") else v
        if macro == "DFHMSD":
            if mapset is None:
                mapset = {**attrs, "name": label}
        elif macro == "DFHMDI":
            maps.append({**attrs, "name": label})
        else:
            row, col = map(int, attrs["POS"].strip("()").split(","))
            attrb = [a.strip() for a in attrs.get("ATTRB", "").strip("()").split(",") if a.strip()]
            fields.append({
                "name": label or None, "row": row, "col": col,
                "length": int(attrs.get("LENGTH", 0)), "attrb": attrb,
                "protected": "UNPROT" not in attrb, "input": "UNPROT" in attrb,
                "fset": "FSET" in attrb, "bright": "BRT" in attrb,
                "color": attrs.get("COLOR"), "hilight": attrs.get("HILIGHT"),
                "initial": attrs.get("INITIAL"),
                "kind": "label" if not label and attrs.get("INITIAL") else ("stopper" if not label else ("input" if "UNPROT" in attrb else "output")),
            })
    return {"mapset": mapset, "maps": maps, "fields": fields}

if __name__ == "__main__":
    print(json.dumps(parse(sys.argv[1]), indent=2))
