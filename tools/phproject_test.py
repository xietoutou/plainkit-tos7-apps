"""Phproject package checks.

Usage: phproject_test.py <mode> <base_url> <login_file> [out_dir]
modes: api (sign-in and access checks), login (file password works),
seed (example projects and tasks), count, ui (Playwright screenshots).
"""
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

mode, BASE, LOGIN = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
OUT = sys.argv[4] if len(sys.argv) > 4 else "."  # ui: screenshot folder


def creds():
    text = open(LOGIN, encoding="utf-8").read()
    user = re.search(r"^Username: *(.*?)\r?$", text, re.M).group(1)
    pw = re.search(r"^Password: *(.*?)\r?$", text, re.M).group(1)
    return user, pw


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def client():
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect)
    return op, jar


def req(op, path, data=None, headers=None, method=None):
    h = dict(headers or {})
    body = None
    if isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode()
        h.setdefault("Content-Type", "application/x-www-form-urlencoded")
    elif isinstance(data, (bytes, str)):
        body = data.encode() if isinstance(data, str) else data
    r = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
    try:
        resp = op.open(r, timeout=60)
        return resp.status, resp.headers, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode("utf-8", "replace")


def csrf(jar):
    for c in jar:
        if c.name == "XSRF-TOKEN":
            return urllib.parse.unquote(c.value)
    return ""


def login(user, pw):
    op, jar = client()
    req(op, "/login")
    st, h, body = req(op, "/login", {"csrf-token": csrf(jar), "to": "/", "username": user, "password": pw})
    ok = st in (302, 303) and "/login" not in (h.get("Location") or "")
    return ok, st, h, op, jar


def api_key(op):
    st, _, body = req(op, "/user")
    m = re.search(r"font-family: monospace;\">([0-9a-f]{40})<", body)
    return m.group(1) if m else ""


def show(name, st, expect):
    good = st in expect if isinstance(expect, (list, tuple, set)) else st == expect
    print(f"{'OK  ' if good else 'FAIL'} {name}: {st}")


user, pw = creds()

if mode == "api":
    op, jar = client()
    for p in ["/issues.json", "/issues/1.json", "/issues/types.json", "/user.json", "/users.json"]:
        st, _, _ = req(op, p)
        show(f"anonymous GET {p}", st, [401, 403, 404])
    st, _, _ = req(op, "/issues.json", json.dumps({"issue": {"subject": "x"}}), {"Content-Type": "application/json"}, "POST")
    show("anonymous POST /issues.json", st, [401, 403])
    st, _, _ = req(op, "/issues.json?key=0000000000000000000000000000000000000000")
    show("made-up API key", st, [401, 403])
    for p in ["/", "/issues", "/admin", "/admin/users", "/issues/new", "/user"]:
        st, h, _ = req(op, p)
        print(f"{'OK  ' if st in (302, 303) and '/login' in (h.get('Location') or '') else 'FAIL'} anonymous {p}: {st} -> {h.get('Location')}")
    for p in ["/config.php", "/uploads/.plainkit-admin-password", "/uploads/", "/tmp/", "/log/", "/db/database.sql", "/vendor/autoload.php", "/install.php"]:
        st, _, body = req(op, p)
        print(f"     anonymous {p}: {st} {len(body)} bytes {body[:60]!r}")
    st, _, body = req(op, "/register")
    print(f"     /register: {st} {'register-username' in body and 'form shown' or 'no form'}")
    st, _, body = req(op, "/register", {"csrf-token": csrf(jar), "register-name": "Eve", "register-username": "evetest", "register-email": "eve@example.com", "register-password": "evepass123"})
    print(f"     POST /register: {st}")
    ok, st, *_ = login("evetest", "evepass123")
    print(f"{'OK  ' if not ok else 'FAIL'} sign-in as the self-registered user refused: {st}")
    ok, st, *_ = login(user, pw + "x")
    print(f"{'OK  ' if not ok else 'FAIL'} wrong password refused: {st}")
    ok, st, *_ = login("nobody", pw)
    print(f"{'OK  ' if not ok else 'FAIL'} unknown user refused: {st}")
    ok, st, *_ = login("admin", "admin")
    print(f"{'OK  ' if not ok else 'FAIL'} admin/admin refused: {st}")
    op2, jar2 = client()
    req(op2, "/login")
    st, _, _ = req(op2, "/login", {"csrf-token": "bad", "to": "/", "username": user, "password": pw})
    show("sign-in with a wrong CSRF token refused", st, [400, 403])
    ok, st, h, op, jar = login(user, pw)
    print(f"{'OK  ' if ok else 'FAIL'} right password: {st} -> {h.get('Location')}")
    for line in h.get_all("Set-Cookie") or []:
        print("     cookie:", re.sub(r"=[^;]{8,}", "=<value>", line))
    st, _, body = req(op, "/issues.json")
    show("signed-in GET /issues.json without API key (session use for the API is off by default)", st, 401)
    key = api_key(op)
    st, _, body = req(op, "/issues.json", headers={"X-API-Key": key})
    show("GET /issues.json with the account's API key", st, 200)
    st, _, body = req(op, "/admin")
    show("signed-in /admin", st, 200)
    fake, _ = client()
    st, h, _ = req(fake, "/", headers={"Cookie": "phproj_token=" + "a" * 64})
    print(f"{'OK  ' if st in (302, 303) else 'FAIL'} made-up session cookie: {st} -> {h.get('Location')}")
    st, _, _ = req(op, "/logout", {"csrf-token": csrf(jar)})
    print(f"     logout: {st}")
    st, h, _ = req(op, "/")
    print(f"{'OK  ' if st in (302, 303) else 'FAIL'} after logout: {st} -> {h.get('Location')}")

elif mode == "login":
    ok, st, h, *_ = login(user, pw)
    print(f"{'OK  ' if ok else 'FAIL'} file password signs in as {user}: {st} -> {h.get('Location')}")

elif mode == "seed":
    ok, st, h, op, jar = login(user, pw)
    assert ok, st
    jh = {"Content-Type": "application/json", "X-API-Key": api_key(op)}

    def issue(**kw):
        if kw.pop("unassigned", False) is False:
            kw.setdefault("assigned_to_id", 1)
        st, _, body = req(op, "/issues.json", json.dumps({"issue": kw}), jh, "POST")
        try:
            iid = json.loads(body)["issue"]["id"]
        except Exception:
            print("FAIL create", kw.get("subject"), st, body[:300])
            return None
        print(f"OK   created #{iid} {kw.get('subject')}")
        return iid

    p1 = issue(subject="Website Redesign", tracker_id=2, description="New layout for the example company site.")
    issue(subject="Draft the page wireframes", tracker_id=1, parent_issue_id=p1, description="Home, about and contact pages.")
    t2 = issue(subject="Pick a colour palette", tracker_id=1, parent_issue_id=p1, description="Three options for review.")
    issue(subject="Contact form sends no confirmation", tracker_id=3, parent_issue_id=p1, description="Steps: fill in the form, press Send, no message is shown.", unassigned=True)
    p2 = issue(subject="Office Move", tracker_id=2, description="Move the team to the new example office.")
    issue(subject="Book the moving van", tracker_id=1, parent_issue_id=p2, description="For the Friday after next.")
    issue(subject="Label the boxes", tracker_id=1, parent_issue_id=p2, description="One colour per room.")
    p3 = issue(subject="Quarterly Report", tracker_id=2, description="Summary of the example quarter.")
    issue(subject="Collect the numbers", tracker_id=1, parent_issue_id=p3, description="Sales and costs of the example quarter.")
    if t2:
        st, _, body = req(op, f"/issues/{t2}/comments.json", {"text": "Option two looks best so far."}, {"X-API-Key": jh["X-API-Key"]})
        print(f"     comment on #{t2}: {st} {body[:120]}")

elif mode == "upload":
    import time
    ok, st, h, op, jar = login(user, pw)
    assert ok, st
    boundary = "----pk" + str(int(time.time()))
    content = b"Example attachment text for the PlainKit test.\n"
    parts = []
    for k, v in (("csrf-token", csrf(jar)), ("issue_id", "3")):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="attachment"; filename="notes.txt"\r\nContent-Type: text/plain\r\n\r\n'.encode() + content + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    st, h, body = req(op, "/issues/upload", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    print(f"     upload: {st} -> {h.get('Location')}")
    st, _, body = req(op, "/issues/3")
    m = re.search(r'/files/(\d+)/([^"]+)"', body)
    print("     file link:", m.group(0) if m else None)
    if m:
        st, _, b = req(op, f"/files/{m.group(1)}/{m.group(2)}")
        print(f"{'OK  ' if st == 200 and 'Example attachment' in b else 'FAIL'} signed-in download: {st} {len(b)} bytes")
        anon, _ = client()
        st, hh, b = req(anon, f"/files/{m.group(1)}/{m.group(2)}")
        print(f"{'OK  ' if st in (302, 401, 403, 404) and 'Example attachment' not in b else 'FAIL'} anonymous download: {st} -> {hh.get('Location')}")

elif mode == "pw":
    # pw <base> <login_file> <password>: does this password sign in as the file's user?
    ok, st, *_ = login(user, sys.argv[4])
    print(f"password {sys.argv[4][:3]}...: {'signs in' if ok else 'refused'} ({st})")

elif mode == "chpw":
    # chpw <base> <login_file> <new password>: change the password in the app (My Account)
    new = sys.argv[4]
    ok, st, h, op, jar = login(user, pw)
    assert ok, st
    st, _, body = req(op, "/user", {"csrf-token": csrf(jar), "old_pass": pw, "new_pass": new, "new_pass_confirm": new})
    print("change in app:", st, "updated" if "Password updated successfully" in body else body[:200])

elif mode == "count":
    ok, st, h, op, jar = login(user, pw)
    assert ok, st
    st, _, body = req(op, "/issues.json?limit=100", headers={"X-API-Key": api_key(op)})
    d = json.loads(body)
    print("issues:", d.get("total_count"), [i.get("subject") or i.get("name") for i in d.get("issues", [])][:12])

elif mode == "ui":
    from playwright.sync_api import sync_playwright

    outside = set()
    errors = []
    host = urllib.parse.urlparse(BASE).netloc
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        pg.on("request", lambda r: outside.add(urllib.parse.urlparse(r.url).netloc) if urllib.parse.urlparse(r.url).netloc not in (host, "") else None)
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        bad = []
        pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        pg.goto(BASE + "/login")
        pg.screenshot(path=f"{OUT}/01-sign-in.png")
        pg.fill("#username", user)
        pg.fill("#password", pw)
        pg.click("button[type=submit]")
        pg.wait_for_load_state("networkidle")
        shots = [("02-dashboard", "/"), ("03-issues", "/issues"), ("04-project", "/issues/1"),
                 ("05-task", "/issues/3"), ("05b-unassigned", "/issues/4"), ("06-new-task", "/issues/new/1"), ("07-admin", "/admin"),
                 ("08-users", "/admin/users"), ("09-account", "/user")]
        for name, path in shots:
            pg.goto(BASE + path)
            pg.wait_for_load_state("networkidle")
            pg.screenshot(path=f"{OUT}/{name}.png")
            print("shot", name, pg.title())
        b.close()
    print("outside hosts:", sorted(outside))
    print("console errors:", errors[:10])
    print("responses >= 400:", bad[:10])
