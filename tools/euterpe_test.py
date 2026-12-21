"""Test helper for the plainkit-euterpe package (Chromium through Playwright).

EUTERPE_BASE=http://<lan-ip>:18216 python euterpe_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  login USER PW                       sign in with the web form, print where it lands and the page text
  shot USER PW OUT.png [STEP...]      sign in (USER "-" = no sign-in), run the steps, save a screenshot
                                      steps: click:TEXT (exact)  play:TEXT (a track, part of its line)  search:WORDS  wait:SECONDS  url:PATH
  hosts USER PW                       sign in, play a track and list every host the browser contacted
"""
import os
import sys
import time
import urllib.parse

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("EUTERPE_BASE", "http://127.0.0.1:18216").rstrip("/")


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def web_login(pg, user, pw):
    pg.goto(BASE + "/", wait_until="networkidle")
    pg.locator("#username").fill(user)
    pg.locator("#password").fill(pw)
    pg.locator("#password").press("Enter")
    pg.wait_for_load_state("networkidle")
    time.sleep(2)


def browser(p):
    b = p.chromium.launch(executable_path=CHROME, args=["--lang=en-US", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": 1280, "height": 800}, locale="en-US")
    return b, ctx


def run_steps(pg, steps):
    for s in steps:
        k, _, v = s.partition(":")
        if k == "click":
            pg.get_by_text(v, exact=True).first.click()
        elif k == "play":
            pg.get_by_text(v).first.click()
        elif k == "search":
            box = pg.locator("input[type=search], #search, input[name=q]").first
            box.fill(v)
            box.press("Enter")
        elif k == "wait":
            time.sleep(float(v))
            continue
        elif k == "url":
            pg.goto(BASE + v, wait_until="networkidle")
        pg.wait_for_load_state("networkidle")
        time.sleep(1.5)


def main():
    from playwright.sync_api import sync_playwright
    mode, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        b, ctx = browser(p)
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
            hosts = set()
            pg.on("request", lambda r: hosts.add(urllib.parse.urlsplit(r.url).netloc))
            web_login(pg, args[0], args[1])
            run_steps(pg, args[2:])
            time.sleep(3)
            print(sorted(hosts))
        b.close()


if __name__ == "__main__":
    main()
