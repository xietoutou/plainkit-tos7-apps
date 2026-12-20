"""Test helper for the plainkit-alerta package (JSON API and Chromium through Playwright).

ALERTA_BASE=http://<lan-ip>:18212 python alerta_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  api USER PW                      sign-in, wrong password, sign-up, anonymous calls, userinfo, keys
  call USER PW METHOD PATH [JSON]  one API call as USER
  alert USER PW RESOURCE EVENT SEVERITY [ENV]  send an alert
  adduser USER PW NAME LOGIN NEWPW [ROLE]      create a user (as an admin)
  login USER PW                    sign in through the web UI, print the page text
  shot USER PW PATH OUT.png        sign in through the web UI, open PATH, save a screenshot
  hosts USER PW PATH...            sign in, open the pages and list every host the browser contacted
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("ALERTA_BASE", "http://127.0.0.1:18212").rstrip("/")


def api(method, path, data=None, token=None):
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + "/api" + path, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw[:200]


def token(user, pw):
    st, d = api("POST", "/auth/login", {"username": user, "password": pw})
    if st != 200:
        raise SystemExit(f"login {user}: {st} {d}")
    return d["token"]


def short(d, n=300):
    s = json.dumps(d, ensure_ascii=False) if not isinstance(d, (bytes, str)) else str(d)
    return s[:n]


def web_login(pg, user, pw):
    pg.goto(BASE + "/login", wait_until="networkidle")
    pg.locator("input[type=text], input[type=email]").first.fill(user)
    pg.locator("input[type=password]").first.fill(pw)
    pg.locator("button:has-text('Sign In'), button:has-text('Log In'), button[type=submit]").first.click()
    time.sleep(3)
    pg.wait_for_load_state("networkidle")


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "api":
        user, pw = args
        st, d = api("GET", "/config")
        print("config: auth_required", d.get("auth_required"), "signup_enabled", d.get("signup_enabled"),
              "provider", d.get("provider"))
        print("wrong password:", *api("POST", "/auth/login", {"username": user, "password": pw + "x"}))
        print("sign-up:", *api("POST", "/auth/signup", {"name": "Eve", "email": "eve@example.com",
                                                        "password": "Eve-password-123"}))
        print("anonymous alerts:", short(api("GET", "/alerts")))
        print("anonymous users:", short(api("GET", "/users")))
        t = token(user, pw)
        print("token ok, length", len(t))
        print("userinfo:", short(api("GET", "/userinfo", token=t), 500))
        st, d = api("GET", "/keys", token=t)
        print("keys:", st, [(k["user"], k["scopes"], k["text"]) for k in d.get("keys", [])])
        st, d = api("GET", "/users", token=t)
        print("users:", st, [(u["login"], u["roles"], u["status"]) for u in d.get("users", [])])
    elif mode == "call":
        user, pw, method, path = args[:4]
        data = json.loads(args[4]) if len(args) > 4 else None
        print(*api(method, path, data, token(user, pw)))
    elif mode == "alert":
        user, pw, res, ev, sev = args[:5]
        env = args[5] if len(args) > 5 else "Production"
        st, d = api("POST", "/alert", {"resource": res, "event": ev, "severity": sev, "environment": env,
                                        "service": ["Storage"], "group": "NAS", "value": "92%",
                                        "text": f"{ev} on {res}", "origin": "plainkit-test"}, token(user, pw))
        print(st, short(d, 200))
    elif mode == "adduser":
        user, pw, name, login, newpw = args[:5]
        role = args[5] if len(args) > 5 else "user"
        print(*api("POST", "/user", {"name": name, "login": login, "email": login if "@" in login else None,
                                     "password": newpw, "roles": [role], "text": "test"}, token(user, pw)))
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            pg = b.new_page(viewport={"width": 1400, "height": 860})
            hosts = set()
            pg.on("request", lambda r: hosts.add(urllib.parse.urlsplit(r.url).netloc))
            user, pw = args[:2]
            if user != "-":  # "-" = no sign-in
                web_login(pg, user, pw)
            if mode == "login":
                print(pg.url)
                print(text(pg)[:1500])
            elif mode == "shot":
                path, out = args[2:4]
                pg.goto(BASE + path, wait_until="networkidle")
                time.sleep(2)
                print(pg.url)
                print(text(pg)[:800])
                pg.screenshot(path=out)
            elif mode == "hosts":
                for path in args[2:]:
                    pg.goto(BASE + path, wait_until="networkidle")
                    time.sleep(2)
                    print(path, "->", pg.url)
                print("hosts:", sorted(hosts))
            b.close()


if __name__ == "__main__":
    main()
