"""FlexGet package checks against a running install (read the password from the login file yourself).

python flexget_test.py anon <base>                    -> anonymous API calls must be refused
python flexget_test.py login <base> <password>        -> right and wrong password
python flexget_test.py task <base> <password> <feed>  -> put a task reading <feed> into the config through the API,
                                                         run it, print the result and the history
"""
import base64, json, sys, urllib.error, urllib.request
from http.cookiejar import CookieJar


def opener():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))


def call(op, method, url, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with op.open(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def login(base, pw):
    op = opener()
    st, txt = call(op, "POST", base + "/api/auth/login/", {"username": "flexget", "password": pw})
    return op, st, txt


def main():
    cmd, base = sys.argv[1], sys.argv[2].rstrip("/")
    if cmd == "anon":
        op = opener()
        for path in ["/api/server/version/", "/api/server/raw_config/", "/api/tasks/", "/api/history/",
                     "/api/server/config/"]:
            st, _ = call(op, "GET", base + path)
            print(f"anon GET {path} -> {st}")
        st, _ = call(op, "POST", base + "/api/tasks/execute/", {"tasks": ["*"]})
        print(f"anon POST /api/tasks/execute/ -> {st}")
        st, _ = call(op, "PUT", base + "/api/user/", {"password": "Zz-0123456789abcdefABCDEF"})
        print(f"anon PUT /api/user/ -> {st}")
    elif cmd == "login":
        pw = sys.argv[3]
        _, st, txt = login(base, pw)
        print("right password ->", st, txt.strip()[:80].replace("\n", " "))
        _, st, txt = login(base, pw + "x")
        print("wrong password ->", st, txt.strip()[:80].replace("\n", " "))
        _, st, txt = login(base, "")
        print("empty password ->", st)
    elif cmd == "task":
        pw, feed = sys.argv[3], sys.argv[4]
        op, st, _ = login(base, pw)
        assert st == 200, st
        st, txt = call(op, "GET", base + "/api/server/version/")
        print("version", st, txt.strip().replace("\n", " ")[:120])
        st, txt = call(op, "GET", base + "/api/server/raw_config/")
        raw = base64.b64decode(json.loads(txt)["raw_config"]).decode()
        new = raw.replace("tasks: {}\n", f"""tasks:
  plainkit-test:
    rss: {feed}
    accept_all: yes
    download: /downloads
""")
        if new == raw and "plainkit-test" not in raw:
            sys.exit("could not find 'tasks: {}' in the config")
        if new != raw:
            st, txt = call(op, "POST", base + "/api/server/raw_config/",
                           {"raw_config": base64.b64encode(new.encode()).decode()})
            print("save config", st, txt.strip().replace("\n", " ")[:160])
        st, txt = call(op, "GET", base + "/api/tasks/")
        print("tasks", st, [t["name"] for t in json.loads(txt)])
        st, txt = call(op, "POST", base + "/api/tasks/execute/",
                       {"tasks": ["plainkit-test"], "progress": False, "summary": True, "loglevel": "info"},
                       timeout=180)
        print("execute", st)
        for line in txt.splitlines():
            line = line.strip()
            if line:
                print("  ", line[:200])
        st, txt = call(op, "GET", base + "/api/history/?per_page=10")
        print("history", st, [(h["task"], h["title"]) for h in json.loads(txt)])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
