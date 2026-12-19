"""Thunderdome package checks against a running install. <base> is http://IP:18199, <login> the
login/admin-password.txt file of the install.

python thunderdome_test.py api   <base> <login>              -> anonymous calls, wrong password, sign-up and guest
                                                                 accounts are refused, a forged cookie is refused
python thunderdome_test.py login <base> <login>              -> prints only whether the password in the file signs in
python thunderdome_test.py seed  <base> <login>              -> creates a made-up second user, a poker game with
                                                                 stories, a retro and a storyboard
python thunderdome_test.py count <base> <login>              -> counts the admin's games, retros and storyboards
python thunderdome_test.py ui    <base> <login> [shots_dir]  -> signs in on the page, opens the game (WebSocket),
                                                                 the retro, the storyboard and admin; prints every
                                                                 request to another site
"""
import http.cookiejar, json, sys, urllib.error, urllib.request
from pathlib import Path


def creds(login):
    d = {}
    for line in Path(login).read_text(encoding="utf-8").splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            d[k.strip()] = v.strip()
    return d["Email"], d["Password"]


class Session:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def call(self, method, path, body=None, headers=None):
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        h.update(headers or {})
        req = urllib.request.Request(self.base + "/api" + path, method=method, headers=h,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with self.op.open(req, timeout=60) as r:
                return r.status, json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(txt)
            except ValueError:
                return e.code, {"error": txt[:150]}

    def login(self, email, password):
        st, d = self.call("POST", "/auth", {"email": email, "password": password})
        self.user = ((d.get("data") or {}).get("user") or {}) if st == 200 else {}
        return st, d


def err(d):
    return str(d.get("error") or "")[:70]


def api(base, login):
    email, pw = creds(login)
    anon = Session(base)
    for path in ["/auth/user", "/admin/users", "/admin/stats", "/teams", "/battles/00000000-0000-0000-0000-000000000000"]:
        st, d = anon.call("GET", path)
        print(f"anon GET {path} -> {st} {err(d)}")
    st, d = anon.call("POST", "/auth/register", {"name": "x", "email": "x@example.com",
                                                 "password1": "secret123", "password2": "secret123"})
    print("sign-up -> ", st, err(d))
    st, d = anon.call("POST", "/auth/guest", {"name": "guest"})
    print("guest account ->", st, err(d))
    print("wrong password ->", Session(base).login(email, pw + "x")[0])
    print("unknown user ->", Session(base).login("nobody@thunderdome.lan", pw)[0])
    s = Session(base)
    st, d = s.login(email, pw)
    print("right password ->", st, "rank", s.user.get("rank"))
    st, d = s.call("GET", "/admin/stats")
    print("admin GET /admin/stats ->", st)
    forged = Session(base)
    forged.op.addheaders = [("Cookie", "sessionId=MTc5NzY0NjI4OHxGb3JnZWQ=")]
    print("forged cookie ->", forged.call("GET", "/auth/user")[0])
    st, d = s.call("DELETE", "/auth/logout")
    print("logout ->", st)
    print("after logout ->", s.call("GET", "/auth/user")[0])


def seed(base, login):
    email, pw = creds(login)
    s = Session(base)
    st, _ = s.login(email, pw)
    uid = s.user["id"]
    print("login", st)
    st, d = s.call("POST", "/admin/users", {"name": "Example Developer", "email": "dev@example.lan",
                                            "password1": "Example-pass-42", "password2": "Example-pass-42"})
    print("create second user ->", st, err(d))
    st, d = s.call("POST", f"/users/{uid}/teams", {"name": "Example Web Team"})
    print("create team ->", st, err(d))
    stories = [
        {"name": "Sign-in with a one-time code", "type": "Story", "priority": 1,
         "description": "As a user I want to sign in with a code sent to my phone."},
        {"name": "Export the monthly report as CSV", "type": "Story", "priority": 2},
        {"name": "Fix the date picker on small screens", "type": "Bug", "priority": 3},
    ]
    st, d = s.call("POST", f"/users/{uid}/battles", {"name": "Sprint 14 planning", "pointValuesAllowed":
                   ["0", "1", "2", "3", "5", "8", "13", "?"], "plans": stories, "pointAverageRounding": "ceil",
                   "autoFinishVoting": True})
    print("create poker game ->", st, err(d))
    st, d = s.call("POST", f"/users/{uid}/retros", {"retroName": "Sprint 13 retro", "maxVotes": 3,
                                                    "brainstormVisibility": "visible", "skipPrimeDirective": True})
    print("create retro ->", st, err(d))
    st, d = s.call("POST", f"/users/{uid}/storyboards", {"storyboardName": "Customer portal journey"})
    print("create storyboard ->", st, err(d))
    count(base, login, s)


def count(base, login, s=None):
    if s is None:
        s = Session(base)
        email, pw = creds(login)
        print("login", s.login(email, pw)[0])
    uid = s.user["id"]
    for kind in ["battles", "retros", "storyboards", "teams"]:
        st, d = s.call("GET", f"/users/{uid}/{kind}")
        data = d.get("data") or []
        print(kind, st, len(data), [x.get("name") or x.get("retroName") or x.get("storyboardName") for x in data][:5])


def ui(base, login, shots=None):
    from urllib.parse import urlparse
    from playwright.sync_api import sync_playwright
    email, pw = creds(login)
    host = urlparse(base).netloc
    outside, ws = [], []
    s = Session(base)
    s.login(email, pw)
    uid = s.user["id"]
    game = (s.call("GET", f"/users/{uid}/battles")[1].get("data") or [{}])[0].get("id")
    retro = (s.call("GET", f"/users/{uid}/retros")[1].get("data") or [{}])[0].get("id")
    board = (s.call("GET", f"/users/{uid}/storyboards")[1].get("data") or [{}])[0].get("id")
    team = (s.call("GET", f"/users/{uid}/teams")[1].get("data") or [{}])[0].get("id")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        pg.set_default_timeout(120000)
        pg.on("request", lambda r: urlparse(r.url).netloc not in (host, "") and not r.url.startswith("data:")
              and outside.append(r.url))
        pg.on("websocket", lambda w: ws.append(w))
        console = []
        pg.on("console", lambda m: m.type == "error" and console.append(m.text[:150]))

        def shot(name):
            pg.wait_for_timeout(2500)
            if shots:
                Path(shots).mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=str(Path(shots) / f"{name}.png"))
            print("page", name, pg.url.replace(base, ""), "|", pg.title())

        pg.goto(base + "/login")
        pg.wait_for_load_state("networkidle")
        shot("01-sign-in")
        pg.get_by_placeholder("Enter your email").fill(email)
        pg.get_by_placeholder("Enter your password").fill(pw)
        pg.keyboard.press("Enter")
        pg.wait_for_url(lambda u: "/login" not in u)
        pg.wait_for_load_state("networkidle")
        shot("02-home")
        if game:
            pg.goto(f"{base}/game/{game}")
            pg.wait_for_load_state("networkidle")
            shot("03-poker-game")
        if retro:
            pg.goto(f"{base}/retro/{retro}")
            pg.wait_for_load_state("networkidle")
            shot("04-retro")
        if board:
            pg.goto(f"{base}/storyboard/{board}")
            pg.wait_for_load_state("networkidle")
            shot("05-storyboard")
        if team:
            pg.goto(f"{base}/team/{team}")
            pg.wait_for_load_state("networkidle")
            shot("06-team")
        pg.goto(f"{base}/admin")
        pg.wait_for_load_state("networkidle")
        shot("07-admin")
        b.close()
    print("websockets:", [(w.url.replace(base.replace("http", "ws"), ""), "closed" if w.is_closed() else "open")
                          for w in ws])
    print("console errors:", console[:6])
    print("requests to other sites:", sorted(set(outside)) or "none")


if __name__ == "__main__":
    mode, base, login = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
    if mode == "api":
        api(base, login)
    elif mode == "login":
        email, pw = creds(login)
        print("login", Session(base).login(email, pw)[0])
    elif mode == "seed":
        seed(base, login)
    elif mode == "count":
        count(base, login)
    elif mode == "ui":
        ui(base, login, sys.argv[4] if len(sys.argv) > 4 else None)
