"""GROWI package checks against a running install. <base> is http://IP:18200, <login> the
login/admin-password.txt file of the install (Username and Password lines).

python growi_test.py api   <base> <login>              -> anonymous calls, sign-up, wrong password and a forged
                                                           cookie are refused, logout ends the session
python growi_test.py login <base> <login>              -> prints only whether the password in the file signs in
python growi_test.py seed  <base> <login>              -> creates made-up wiki pages and a second user
python growi_test.py count <base> <login>              -> lists the pages under /
python growi_test.py ui    <base> <login> [shots_dir]  -> signs in on the page, opens the home page, a page, the
                                                           editor, the page list and admin; prints every request
                                                           to another site and the WebSockets
"""
import http.cookiejar, json, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path


def creds(login):
    d = {}
    for line in Path(login).read_text(encoding="utf-8").splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            d[k.strip()] = v.strip()
    return d["Username"], d["Password"]


class Session:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def call(self, method, path, body=None):
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        req = urllib.request.Request(self.base + path, method=method, headers=h,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with self.op.open(req, timeout=60) as r:
                txt = r.read().decode()
                try:
                    return r.status, json.loads(txt or "{}")
                except ValueError:
                    return r.status, {"raw": txt[:150]}
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(txt)
            except ValueError:
                return e.code, {"raw": txt[:150]}

    def login(self, user, password):
        st, d = self.call("POST", "/_api/v3/login", {"loginForm": {"username": user, "password": password}})
        ok = st == 200 and d.get("redirectTo") == "/"
        return ok, d


def short(d):
    if "errors" in d:
        return ";".join(str(e.get("code") or e.get("message")) for e in d["errors"])[:80]
    return str(d.get("redirectTo") or d.get("raw") or "")[:80]


def api(base, login):
    user, pw = creds(login)
    anon = Session(base)
    for path in ["/_api/v3/personal-setting", "/_api/v3/users", "/_api/v3/app-settings",
                 "/_api/v3/page-listing/root", "/_api/v3/page?path=%2F"]:
        st, d = anon.call("GET", path)
        print(f"anon GET {path} -> {st} {short(d)}")
    st, d = anon.call("POST", "/_api/v3/page", {"path": "/anon-test", "body": "x"})
    print("anon create page ->", st, short(d))
    st, d = anon.call("POST", "/_api/v3/register", {"registerForm": {"name": "x", "username": "intruder",
                      "email": "x@example.com", "password": "intruder-pass-1"}})
    print("sign-up ->", st, short(d))
    print("wrong password ->", Session(base).login(user, pw + "x"))
    print("unknown user ->", Session(base).login("nobody", pw))
    s = Session(base)
    ok, d = s.login(user, pw)
    print("right password ->", ok, [(c.name, c.domain) for c in s.jar])
    st, d = s.call("GET", "/_api/v3/personal-setting")
    print("signed in personal-setting ->", st, "admin", (d.get("currentUser") or {}).get("admin"))
    forged = Session(base)
    forged.op.addheaders = [("Cookie", "connect.sid=s%3Aforged.AAAA")]
    print("forged cookie ->", forged.call("GET", "/_api/v3/personal-setting")[0])
    st, d = s.call("POST", "/_api/v3/logout", {})
    print("logout ->", st)
    print("after logout ->", s.call("GET", "/_api/v3/personal-setting")[0])


PAGES = {
    "/Team/Onboarding": "# Onboarding\n\nWelcome to the team wiki.\n\n## First week\n\n- [ ] Get a laptop and an "
                        "account\n- [ ] Read [[/Team/Coding guidelines]]\n- [ ] Pair with a teammate on a small "
                        "fix\n\n## Useful links\n\n| What | Where |\n|---|---|\n| Coding guidelines | "
                        "/Team/Coding guidelines |\n| Release checklist | /Team/Release checklist |\n",
    "/Team/Coding guidelines": "# Coding guidelines\n\n1. Small pull requests, one topic each.\n2. Tests for "
                               "every bug fix.\n3. Names say what a thing is, not how it works.\n\n```python\n"
                               "def total(prices):\n    return sum(prices)\n```\n",
    "/Team/Release checklist": "# Release checklist\n\n- [x] Changelog updated\n- [x] Version bumped\n"
                               "- [ ] Backup taken\n- [ ] Tag pushed\n",
    "/Meetings/2026-12-15 Weekly": "# Weekly meeting 2026-12-15\n\n**Present:** Admin, Example Developer\n\n"
                                   "## Decisions\n\n- Move the release to Thursday.\n\n## Actions\n\n"
                                   "- Example Developer: update the release checklist.\n",
}


def seed(base, login):
    user, pw = creds(login)
    s = Session(base)
    print("login", s.login(user, pw)[0])
    for path, body in PAGES.items():
        st, d = s.call("POST", "/_api/v3/page", {"path": path, "body": body, "grant": 1})
        print("create", path, "->", st, short(d))
    st, d = s.call("POST", "/_api/v3/users/invite", {"shapedEmailList": ["dev@example.lan"], "sendEmail": False})
    print("invite second user ->", st, short(d) or list(d.keys()))
    count(base, login, s)


def count(base, login, s=None):
    if s is None:
        s = Session(base)
        user, pw = creds(login)
        print("login", s.login(user, pw)[0])
    for parent in ["/", "/Team", "/Meetings"]:
        st, d = s.call("GET", "/_api/v3/page-listing/children?path=" + urllib.parse.quote(parent))
        print(parent, st, [p.get("path") for p in d.get("children", [])])


def ui(base, login, shots=None):
    from playwright.sync_api import sync_playwright
    user, pw = creds(login)
    host = urllib.parse.urlparse(base).netloc
    outside, ws, console = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        pg.set_default_timeout(180000)
        pg.on("request", lambda r: urllib.parse.urlparse(r.url).netloc not in (host, "")
              and not r.url.startswith(("data:", "blob:")) and outside.append(r.url))
        pg.on("websocket", lambda w: ws.append(w.url))
        pg.on("console", lambda m: m.type == "error" and console.append(m.text[:150]))

        def shot(name, wait=3000):
            pg.wait_for_timeout(wait)
            if shots:
                Path(shots).mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=str(Path(shots) / f"{name}.png"))
            print("page", name, pg.url.replace(base, ""), "|", pg.title())

        pg.goto(base + "/login")
        pg.wait_for_load_state("networkidle")
        shot("01-sign-in")
        pg.get_by_placeholder("Username or E-mail").fill(user)
        pg.get_by_placeholder("Password").fill(pw)
        pg.keyboard.press("Enter")
        pg.wait_for_url(lambda u: "/login" not in u)
        pg.wait_for_load_state("networkidle")
        shot("02-home")
        pg.goto(base + "/Team/Onboarding")
        pg.wait_for_load_state("networkidle")
        shot("03-page")
        pg.goto(base + "/Team/Coding%20guidelines#edit")
        pg.wait_for_load_state("networkidle")
        shot("04-editor", 6000)
        pg.goto(base + "/Meetings/2026-12-15%20Weekly")
        pg.wait_for_load_state("networkidle")
        shot("05-meeting")
        pg.goto(base + "/admin/security")
        pg.wait_for_load_state("networkidle")
        shot("06-admin-security")
        b.close()
    print("websockets:", sorted(set(w.replace(base.replace("http", "ws"), "") for w in ws)))
    print("console errors:", console[:6])
    print("requests to other sites:", sorted(set(outside)) or "none")


if __name__ == "__main__":
    mode, base, login = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
    if mode == "api":
        api(base, login)
    elif mode == "login":
        user, pw = creds(login)
        print("login", Session(base).login(user, pw)[0])
    elif mode == "seed":
        seed(base, login)
    elif mode == "count":
        count(base, login)
    elif mode == "ui":
        ui(base, login, sys.argv[4] if len(sys.argv) > 4 else None)
