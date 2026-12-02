"""pytest-bdd steps for generated.feature. Requires the API on CU00_API (default http://localhost:8080), dev profile."""
import json, os, time, urllib.error, urllib.parse, urllib.request
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

API = os.environ.get("CU00_API", "http://localhost:8080")
scenarios(os.path.join(os.path.dirname(__file__), "..", "features", "generated.feature"))
IDS = [f"ZT{i:04d}" for i in range(1, 22)]

def call(method, path, token=None, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        raw = e.read()
        return e.code, (json.loads(raw) if raw else None)

def login(user, pwd):
    return call("POST", "/api/auth/login", body={"userId": user, "password": pwd})[1]["token"]

@pytest.fixture(scope="session")
def admin_token():
    return login("admin", "admin123")

@pytest.fixture(scope="session", autouse=True)
def test_users(admin_token):
    created = [uid for uid in IDS if call("POST", "/api/admin/users", admin_token,
               {"userId": uid, "firstName": "Test", "lastName": uid, "password": "PASSWORD", "userType": "U"})[0] < 300]
    yield
    for uid in created:
        call("DELETE", f"/api/admin/users/record?userId={uid}", admin_token)

@pytest.fixture
def ctx():
    return {}

@given(parsers.parse('the user store contains 21 test users "{a}" to "{b}"'))
def store(test_users):
    pass

@given("I am signed on as administrator")
def signed_on(ctx, admin_token):
    ctx["token"] = admin_token

def lst(ctx, token, **q):
    ctx["status"], ctx["body"] = call("GET", "/api/admin/users?" + urllib.parse.urlencode(q), token)

@when(parsers.parse('I list users starting at "{start}"'))
def list_start(ctx, start): lst(ctx, ctx["token"], startId=start)

@when(parsers.parse('I list users starting at "{start}" after "{key}"'))
def list_after(ctx, start, key): lst(ctx, ctx["token"], startId=start, after=key)

@when(parsers.parse('I list users starting at "{start}" before "{key}"'))
def list_before(ctx, start, key): lst(ctx, ctx["token"], startId=start, before=key)

@when("I list users with both cursors")
def both(ctx): lst(ctx, ctx["token"], after="ZT0001", before="ZT0005")

@when("I list users without a token")
def no_token(ctx): lst(ctx, None)

@when("I list users as a regular user")
def regular(ctx): lst(ctx, login("user", "user123"))

@when("I page through the list 100 times")
def perf(ctx):
    t = []
    for i in range(100):
        s = time.perf_counter(); call("GET", "/api/admin/users?startId=ZT&after=" + IDS[i % 20], ctx["token"]); t.append((time.perf_counter() - s) * 1000)
    ctx["p95"] = sorted(t)[94]; ctx["timings"] = t

@then(parsers.parse('I see {n:d} users from "{first}" to "{last}"'))
def see_range(ctx, n, first, last):
    ids = [r["userId"] for r in ctx["body"]["rows"]]
    assert len(ids) == n and ids[0] == first and ids[-1] == last and ids == sorted(ids), ids

@then(parsers.parse("I see {n:d} users"))
def see_n(ctx, n): assert len(ctx["body"]["rows"]) == n

@then(parsers.parse('the first user is "{uid}"'))
def first(ctx, uid): assert ctx["body"]["rows"][0]["userId"] == uid

@then("a next page is available")
def has_next(ctx): assert ctx["body"]["hasNext"] is True

@then("no next page is available")
def no_next(ctx): assert ctx["body"]["hasNext"] is False

@then(parsers.parse('the message is "{msg}"'))
def message(ctx, msg): assert ctx["body"]["message"] == msg

@then("no row contains a password field")
def no_pwd(ctx):
    assert all(set(r) == {"userId", "firstName", "lastName", "userType"} for r in ctx["body"]["rows"])

@then(parsers.parse("the response status is {code:d}"))
def status(ctx, code): assert ctx["status"] == code, (ctx["status"], ctx["body"])

@then(parsers.parse("the p95 response time is below {ms:d} ms"))
def p95(ctx, ms):
    print(f"p95={ctx['p95']:.1f}ms"); assert ctx["p95"] < ms
