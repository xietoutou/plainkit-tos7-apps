"""Kuvasz package checks. Usage:
python tools/kuvasz_test.py login <user> <password> <cookiefile>   -> wrong/right login, save session
python tools/kuvasz_test.py create <cookiefile>                     -> HTTP + ICMP monitors
python tools/kuvasz_test.py status <cookiefile>                     -> monitors and their state
python tools/kuvasz_test.py session <cookiefile>                    -> is the saved session still valid
python tools/kuvasz_test.py apikey <key>                            -> REST API with X-API-KEY (and a wrong key)
"""
import http.cookiejar, json, sys, urllib.error, urllib.parse, urllib.request

BASE = "http://172.21.78.227:18158"


def opener(jar):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect)


def call(op, method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Accept": "application/json", **({"Content-Type": "application/json"} if data else {}), **(headers or {})}
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    try:
        with op.open(req, timeout=30) as r:
            raw = r.read()
            return r.status, raw, r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers


def login(user, pw, jar):
    op = opener(jar)
    form = urllib.parse.urlencode({"username": user, "password": pw}).encode()
    req = urllib.request.Request(BASE + "/auth/login", data=form, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        r = op.open(req, timeout=30); return r.status, r.headers.get("Location")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location")


def main():
    cmd = sys.argv[1]
    if cmd == "login":
        user, pw, cf = sys.argv[2:5]
        bad = http.cookiejar.MozillaCookieJar()
        print("wrong password:", login(user, pw + "x", bad), "cookies", [c.name for c in bad])
        st, _, _ = call(opener(bad), "GET", "/api/v2/http-monitors")
        print("api after wrong login:", st)
        jar = http.cookiejar.MozillaCookieJar(cf)
        print("right password:", login(user, pw, jar), "cookies", [c.name for c in jar])
        st, raw, _ = call(opener(jar), "GET", "/api/v2/http-monitors")
        print("api after login:", st, raw[:120])
        st, raw, _ = call(opener(jar), "GET", "/")
        print("dashboard:", st)
        jar.save(ignore_discard=True, ignore_expires=True)
    elif cmd in ("create", "status", "session"):
        jar = http.cookiejar.MozillaCookieJar(sys.argv[2]); jar.load(ignore_discard=True, ignore_expires=True)
        op = opener(jar)
        if cmd == "session":
            st, raw, h = call(op, "GET", "/api/v2/http-monitors")
            print("saved session api:", st); st, raw, h = call(op, "GET", "/")
            print("saved session dashboard:", st, h.get("Location")); return
        if cmd == "create":
            for b in ({"name": "kuvasz-health", "url": BASE + "/api/v2/health", "uptimeCheckInterval": 60},
                      {"name": "example", "url": "https://example.com", "uptimeCheckInterval": 60},
                      {"name": "dead-port", "url": "http://172.21.78.227:18999/", "uptimeCheckInterval": 60}):
                st, raw, _ = call(op, "POST", "/api/v2/http-monitors", b); print("create http", b["name"], st, raw[:150])
            for b in ({"name": "ping-wsl-host", "host": "172.21.78.227", "uptimeCheckInterval": 60},
                      {"name": "ping-1.1.1.1", "host": "1.1.1.1", "uptimeCheckInterval": 60}):
                st, raw, _ = call(op, "POST", "/api/v2/icmp-monitors", b); print("create icmp", b["name"], st, raw[:150])
        for kind in ("http-monitors", "icmp-monitors"):
            st, raw, _ = call(op, "GET", f"/api/v2/{kind}")
            for m in json.loads(raw) if st == 200 else []:
                print(kind, m["name"], m.get("uptimeStatus"), m.get("sslStatus", ""), (m.get("uptimeError") or "")[:90])
            if st != 200: print(kind, st, raw[:200])
    elif cmd == "apikey":
        op = opener(http.cookiejar.CookieJar())
        st, raw, _ = call(op, "GET", "/api/v2/http-monitors", headers={"X-API-KEY": sys.argv[2]})
        print("api key:", st, raw[:100])
        st, raw, _ = call(op, "GET", "/api/v2/http-monitors", headers={"X-API-KEY": sys.argv[2] + "x"})
        print("wrong api key:", st)
        st, raw, _ = call(op, "GET", "/api/v2/http-monitors")
        print("no auth:", st)


if __name__ == "__main__":
    main()
