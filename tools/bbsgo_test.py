"""Browser test for the plainkit-bbs-go package (Chromium through Playwright).

BBS_BASE=http://<lan-ip>:18211 python bbsgo_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes: login USER PW | badpw USER | look USER PW PATH | post USER PW TITLE | signup NICK EMAIL PW |
       chpw USER OLD NEW | shot USER PW PATH OUT
USER "-" in look/shot means no sign-in.
"""
import base64
import json
import os
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("BBS_BASE", "http://127.0.0.1:18211").rstrip("/")
WAIT = int(os.environ.get("BBS_WAIT", "30000"))


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def api(method, path, data=None, token=None):
    """JSON API call. Sign-in needs a captcha: `cap` saves the classic 4-digit image, read it, then `apilogin`."""
    h = {"Content-Type": "application/json"}
    if token:
        h["X-User-Token"] = token
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
    return json.load(urllib.request.urlopen(req, timeout=30))


def captcha_note(pg):
    vis = pg.locator("[class*=captcha]:visible, [class*=gocaptcha]:visible")
    if vis.count():
        print("captcha shown:", vis.count())


def login(pg, user, pw):
    pg.goto(BASE + "/user/signin", wait_until="networkidle")
    pg.locator("input[name=username]").fill(user)
    pg.locator("input[name=password]").fill(pw)
    pg.locator("form").get_by_role("button", name="Sign in").click()
    try:
        pg.wait_for_url(lambda u: "/user/signin" not in u, timeout=15000)
    except Exception:
        captcha_note(pg)
    pg.wait_for_load_state("networkidle")
    time.sleep(1)
    return pg.url


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={"width": 1280, "height": 860})
        ctx.set_default_timeout(WAIT)
        pg = ctx.new_page()
        hosts = set()
        pg.on("request", lambda r: hosts.add(r.url.split("/")[2]))
        if mode == "cap":
            r = api("GET", "/api/captcha/request")["data"]
            open(args[0], "wb").write(base64.b64decode(r["captchaBase64"]))
            print("captchaId:", r["captchaId"], "image:", args[0])
        elif mode == "apilogin":
            r = api("POST", "/api/login/signin", {"username": args[0], "password": args[1], "captchaId": args[2],
                                                  "captchaCode": args[3], "captchaProtocol": 1})
            print("signin:", r.get("success"), r.get("message"))
            tok = ((r.get("data") or {}).get("token")) if r.get("success") else None
            if tok:
                host = BASE.split("/")[2].split(":")[0]
                ctx.add_cookies([{"name": "bbsgo_token", "value": tok, "domain": host, "path": "/"}])
                me = api("GET", "/api/user/current", token=tok).get("data") or {}
                print("current user:", me.get("username"), "roles:", me.get("roles"))
                for path in args[4:]:
                    out = None
                    if "=" in path:
                        path, out = path.split("=", 1)
                    pg.goto(BASE + path, wait_until="networkidle")
                    time.sleep(2)
                    print("==", pg.url)
                    print("page:", text(pg)[:1200])
                    if out:
                        pg.screenshot(path=out)
                        print("saved", out)
                if os.environ.get("BBS_TOKEN_OUT"):
                    open(os.environ["BBS_TOKEN_OUT"], "w").write(tok)
        elif mode == "call":
            # call METHOD PATH [JSON]  (token from BBS_TOKEN)
            r = api(args[0], args[1], json.loads(args[2]) if len(args) > 2 else None, os.environ.get("BBS_TOKEN"))
            print(json.dumps(r, ensure_ascii=False)[:1500])
        elif mode == "login":
            print("after login:", login(pg, args[0], args[1]))
            r = pg.evaluate("fetch('/api/user/current').then(r => r.json())")
            d = (r or {}).get("data") or {}
            print("current user:", d.get("username"), "roles:", d.get("roles"))
        elif mode == "badpw":
            print("after login:", login(pg, args[0], "wrong-password-123"))
            time.sleep(2)
            print("page:", text(pg)[:300])
            r = pg.evaluate("fetch('/api/user/current').then(r => r.json())")
            print("current user:", ((r or {}).get("data") or {}).get("username"))
        elif mode in ("look", "shot"):
            if args[0] != "-":
                login(pg, args[0], args[1])
            pg.goto(BASE + args[2], wait_until="networkidle")
            time.sleep(2)
            print(pg.url)
            if mode == "shot":
                pg.screenshot(path=args[3])
                print("saved", args[3])
            else:
                print("page:", text(pg)[:1500])
        elif mode == "post":
            login(pg, args[0], args[1])
            pg.goto(BASE + "/topic/create", wait_until="networkidle")
            time.sleep(1)
            print(pg.url)
            print("inputs:", [(i.get_attribute("name"), i.get_attribute("placeholder")) for i in pg.locator("input, textarea").all()])
            print("editables:", pg.locator("[contenteditable=true]").count())
            print("page:", text(pg)[:600])
        elif mode == "signup":
            pg.goto(BASE + "/user/signup", wait_until="networkidle")
            pg.locator("input[name=nickname]").fill(args[0])
            pg.locator("input[name=email]").fill(args[1])
            pg.locator("input[name=password]").fill(args[2])
            pg.locator("input[name=rePassword]").fill(args[2])
            pg.locator("form").get_by_role("button", name="Sign up").click()
            time.sleep(3)
            captcha_note(pg)
            print(pg.url)
            print("page:", text(pg)[:400])
            r = pg.evaluate("fetch('/api/user/current').then(r => r.json())")
            print("current user:", ((r or {}).get("data") or {}).get("nickname"))
        print("hosts:", sorted(hosts))
        b.close()


if __name__ == "__main__":
    main()
