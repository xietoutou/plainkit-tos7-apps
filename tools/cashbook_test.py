"""Test helper for the plainkit-cashbook package (Chromium through Playwright).

CASHBOOK_BASE=http://<lan-ip>:18230 python cashbook_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  login USER PW                       sign in on /login (USER "@NAME" = admin back end on /admin/login as NAME), print where it lands and the page text
  shot USER PW OUT.png [STEP...]      sign in (USER "-" = no sign-in), run the steps, save a screenshot
                                      steps: url:PATH  click:TEXT (exact)  dbl:TEXT  fill:SELECTOR=TEXT
                                             sel:CSS (click)  js:CODE  press:KEY  wait:SECONDS  choose:TEXT=LOCALFILE (click TEXT, pick the file)
  hosts USER PW [STEP...]             sign in (USER "-" = no sign-in), run the steps and list every host
                                      the browser contacted with the first address asked there, and the
                                      WebSockets opened (and whether a frame came back)
"""
import os
import sys
import time
import urllib.parse

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("CASHBOOK_BASE", "http://127.0.0.1:18230").rstrip("/")


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def web_login(pg, user, pw):
    if user.startswith("@"):
        # admin back end: account and password inputs, then the sign-in button
        pg.goto(BASE + "/admin/login", wait_until="networkidle")
        time.sleep(1.5)
        ins = pg.locator("form input, input")
        ins.nth(0).fill(user[1:])
        pg.locator("input[type=password]").first.fill(pw)
        pg.locator("input[type=password]").first.press("Enter")
    else:
        pg.goto(BASE + "/login", wait_until="networkidle")
        time.sleep(1.5)
        pg.locator("#username").fill(user)
        pg.locator("#password").fill(pw)
        pg.locator("button[type=submit]").first.click()
    pg.wait_for_load_state("networkidle")
    time.sleep(2.5)

def vis(pg, v):
    return pg.locator('text="%s" >> visible=true' % v).first


def run_steps(pg, steps):
    for s in steps:
        k, _, v = s.partition(":")
        if k == "url":
            pg.goto(BASE + v, wait_until="networkidle")
        elif k == "click":
            vis(pg, v).click()
        elif k == "dbl":
            vis(pg, v).dblclick()
        elif k == "fill":
            sel, _, val = v.partition("=")
            pg.locator(sel).first.fill(val)
        elif k == "choose":
            label, _, path = v.partition("=")
            with pg.expect_file_chooser() as fc:
                vis(pg, label).click()
            fc.value.set_files(path)
        elif k == "sel":
            pg.locator(v).first.click()
        elif k == "js":
            pg.evaluate(v)
        elif k == "press":
            pg.keyboard.press(v)
        elif k == "type":
            pg.keyboard.type(v, delay=15)
        elif k == "wait":
            time.sleep(float(v))
            continue
        pg.wait_for_load_state("networkidle")
        time.sleep(1.5)


def main():
    from playwright.sync_api import sync_playwright
    mode, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--lang=en-US"])
        ctx = b.new_context(viewport={"width": 1280, "height": 800}, locale="en-US")
        pg = ctx.new_page()
        if mode == "login":
            web_login(pg, args[0], args[1])
            print(pg.url, "|", text(pg)[:500])
        elif mode == "shot":
            user, pw, out, steps = args[0], args[1], args[2], args[3:]
            if user != "-":
                web_login(pg, user, pw)
            else:
                pg.goto(BASE + "/", wait_until="networkidle")
            run_steps(pg, steps)
            pg.screenshot(path=out)
            print(pg.url, "|", text(pg)[:400])
        elif mode == "hosts":
            hosts = {}
            pg.on("request", lambda r: hosts.setdefault(urllib.parse.urlsplit(r.url).netloc, r.url))
            wss = []
            pg.on("websocket", lambda w: (wss.append(w.url), w.on("framereceived", lambda f: wss.append("frame from " + w.url.split("?")[0]))))
            if args[0] != "-":
                web_login(pg, args[0], args[1])
            run_steps(pg, args[2:])
            time.sleep(3)
            for h in sorted(hosts):
                print(h, hosts[h][:150])
            for w in sorted(set(x.split("?")[0] if not x.startswith("frame") else x for x in wss)):
                print("websocket", w)
        b.close()


if __name__ == "__main__":
    main()
