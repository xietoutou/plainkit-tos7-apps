"""Test helper for the plainkit-karaokedock package (Chromium through Playwright).

KD_BASE=http://<lan-ip>:18244 python karaokedock_test.py <mode> [args]
KD_VIEW=390x844 gives a phone sized window (default 1280x800).
Use a LAN address (not localhost), like http://NAS-IP.
KD_STATE=FILE keeps the sign-in in FILE after the first sign-in and reuses it.
Modes:
  login USER PW                       sign in with USER and PW, print where it lands and the page text
  shot USER PW OUT.png [STEP...]      sign in (USER "-" = no sign-in), run the steps, save a screenshot
                                      steps: url:PATH  click:TEXT (exact)  dbl:TEXT  fill:SELECTOR=TEXT
                                             sel:CSS (click)  js:CODE  press:KEY  wait:SECONDS  choose:TEXT=LOCALFILE (click TEXT, pick the file)
  buttons USER PW [STEP...]           sign in, run the steps, list the buttons and links (label, title, text, link)
  hosts USER PW [STEP...]             sign in (USER "-" = no sign-in), run the steps and list every host
                                      the browser contacted with the first address asked there, and the
                                      WebSockets opened (and whether a frame came back)
"""
import os
import sys
import time
import urllib.parse

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("KD_BASE", "http://127.0.0.1:18244").rstrip("/")
VIEW = [int(x) for x in os.environ.get("KD_VIEW", "1280x800").split("x")]


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def web_login(pg, user, pw):
    pg.goto(BASE + "/admin", wait_until="networkidle")
    time.sleep(2)
    pg.locator("input[type=text], input[name=username], input[autocomplete=username]").first.fill(user)
    pg.locator("input[type=password]").first.fill(pw)
    pg.locator("input[type=password]").first.press("Enter")
    pg.wait_for_load_state("networkidle")
    time.sleep(3)


def vis(pg, v):
    # the first-start welcome dialog covers the page: close it before clicking
    pg.evaluate("document.querySelectorAll('dialog#welcome-message[open]').forEach(d => d.close())")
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
            r = pg.evaluate(v)
            if r is not None:
                print("js:", r)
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
        state = os.environ.get("KD_STATE")
        reuse = bool(state and os.path.exists(state))
        ctx = b.new_context(viewport={"width": VIEW[0], "height": VIEW[1]}, locale="en-US",
                            storage_state=state if reuse else None)
        pg = ctx.new_page()
        if reuse:
            # the sign-in is kept in the saved browser state (the app allows 5 sign-ins per 15 minutes)
            globals()["web_login"] = lambda pg, user, pw: (pg.goto(BASE + "/admin", wait_until="networkidle"), time.sleep(2))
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
        elif mode == "buttons":
            web_login(pg, args[0], args[1])
            run_steps(pg, args[2:])
            for b_ in pg.evaluate("[...document.querySelectorAll('button,a')].map(e => [e.tagName, e.getAttribute('aria-label'), e.title, e.innerText.trim().slice(0, 30), e.getAttribute('href')])"):
                print(b_)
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
        if state and not reuse and args and args[0] != "-":
            ctx.storage_state(path=state)
        b.close()


if __name__ == "__main__":
    main()
