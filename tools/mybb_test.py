"""Test helper for the plainkit-mybb package (Chromium through Playwright).

MYBB_BASE=http://<lan-ip>:18222 python mybb_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  login USER PW                       sign in with the web form, print where it lands and the page text
  shot USER PW OUT.png [STEP...]      sign in (USER "-" = no sign-in), run the steps, save a screenshot
                                      steps: acp (sign in to the admin CP too)  url:PATH  click:TEXT (exact)  dbl:TEXT  fill:SELECTOR=TEXT
                                             sel:CSS (click)  js:CODE  press:KEY  wait:SECONDS  choose:TEXT=LOCALFILE (click TEXT, pick the file)
  hosts USER PW [STEP...]             sign in, run the steps and list every host the browser contacted
"""
import os
import sys
import time
import urllib.parse

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("MYBB_BASE", "http://127.0.0.1:18222").rstrip("/")


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


CREDS = {}


def web_login(pg, user, pw, path="/member.php?action=login"):
    CREDS["u"], CREDS["p"] = user, pw
    pg.goto(BASE + path, wait_until="networkidle")
    pg.locator("input[name=username] >> visible=true").first.fill(user)
    pg.locator("input[type=password] >> visible=true").first.fill(pw)
    pg.locator("input[type=password] >> visible=true").first.press("Enter")
    pg.wait_for_load_state("networkidle")
    time.sleep(2)


def vis(pg, v):
    # the page has hidden copies of the names (other layouts): use the visible one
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
        elif k == "acp":
            web_login(pg, CREDS["u"], CREDS["p"], "/admin/index.php")
            continue
        elif k == "js":
            pg.evaluate(v)
        elif k == "press":
            pg.keyboard.press(v)
        elif k == "wait":
            time.sleep(float(v))
            continue
        pg.wait_for_load_state("networkidle")
        time.sleep(1.5)


def main():
    from playwright.sync_api import sync_playwright
    mode, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--lang=en-US", "--autoplay-policy=no-user-gesture-required"])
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
            hosts = set()
            seen = {}
            pg.on("request", lambda r: seen.setdefault(urllib.parse.urlsplit(r.url).netloc, r.url))
            pg.on("request", lambda r: hosts.add(urllib.parse.urlsplit(r.url).netloc))
            web_login(pg, args[0], args[1])
            run_steps(pg, args[2:])
            time.sleep(3)
            print(sorted(hosts))
            for h, u in sorted(seen.items()):
                if h != urllib.parse.urlsplit(BASE).netloc:
                    print("first request to", h, ":", u)
        b.close()


if __name__ == "__main__":
    main()
