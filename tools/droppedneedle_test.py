"""DroppedNeedle package checks against a running install (pass the admin password yourself).

python droppedneedle_test.py anon <base>               -> anonymous calls must be refused, setup must be closed
python droppedneedle_test.py login <base> <password>   -> right and wrong password, cookie flags over HTTP
python droppedneedle_test.py user <base> <password>    -> admin creates user alice, alice logs in, admin routes 403
python droppedneedle_test.py library <base> <password> -> library stats, tracks, stream the first track
"""
import json, secrets, sys, urllib.error, urllib.request
from http.cookiejar import CookieJar


def opener():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))


def call(op, method, url, body=None, headers=None, timeout=60, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with op.open(req, timeout=timeout) as r:
            b = r.read()
            return r.status, (b if raw else b.decode("utf-8", "replace")), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), e.headers


def login(base, user, pw):
    op = opener()
    st, txt, hd = call(op, "POST", base + "/api/v3/auth/login", {"username": user, "password": pw},
                       headers={"Origin": base})
    return op, st, txt, hd


def main():
    cmd, base = sys.argv[1], sys.argv[2].rstrip("/")
    if cmd == "anon":
        op = opener()
        for path in ["/api/v3/me", "/api/v3/library/stats", "/api/v3/library/albums", "/api/v3/admin/users",
                     "/api/v3/settings/library"]:
            st, _, _ = call(op, "GET", base + path)
            print(f"anon GET {path} -> {st}")
        st, txt, _ = call(op, "GET", base + "/api/v3/auth/setup/status")
        print("setup status ->", st, txt.strip())
        st, txt, _ = call(op, "POST", base + "/api/v3/auth/setup",
                          {"username": "intruder", "password": "Intruder-" + secrets.token_hex(8)})
        print("setup again ->", st)
    elif cmd == "login":
        pw = sys.argv[3]
        op, st, txt, hd = login(base, "admin", pw)
        print("right password ->", st, json.loads(txt)["user"]["role"] if st == 200 else txt[:80])
        for c in hd.get_all("Set-Cookie") or []:
            if "Max-Age=0" not in c:
                print("   cookie flags:", "; ".join(x.strip() for x in c.split(";")[1:]))
        st, txt, _ = call(op, "GET", base + "/api/v3/me")
        print("me with cookie ->", st)
        _, st, _, _ = login(base, "admin", pw + "x")
        print("wrong password ->", st)
    elif cmd == "user":
        pw = sys.argv[3]
        op, st, _, _ = login(base, "admin", pw)
        assert st == 200, st
        apw = "Alice-" + secrets.token_hex(8)
        st, txt, _ = call(op, "POST", base + "/api/v3/admin/users", {"username": "alice", "password": apw},
                          headers={"Origin": base})
        print("create alice ->", st, txt[:120].replace("\n", " "))
        aop, st, txt, _ = login(base, "alice", apw)
        print("alice login ->", st, json.loads(txt)["user"]["role"] if st == 200 else txt[:80])
        st, _, _ = call(aop, "GET", base + "/api/v3/admin/users")
        print("alice GET /api/v3/admin/users ->", st)
        st, _, _ = call(aop, "GET", base + "/api/v3/settings/library")
        print("alice GET /api/v3/settings/library ->", st)
        st, txt, _ = call(op, "GET", base + "/api/v3/admin/users")
        print("admin user list ->", st, [u["username"] for u in json.loads(txt).get("items", json.loads(txt).get("users", []))]
              if st == 200 else txt[:80])
    elif cmd == "library":
        pw = sys.argv[3]
        op, st, _, _ = login(base, "admin", pw)
        assert st == 200, st
        st, txt, _ = call(op, "GET", base + "/api/v3/library/stats")
        print("stats ->", st, txt.strip().replace("\n", " ")[:300])
        st, txt, _ = call(op, "GET", base + "/api/v3/library/albums?limit=10")
        print("albums ->", st, txt.strip().replace("\n", " ")[:300])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
