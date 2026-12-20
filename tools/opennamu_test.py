"""Browser test for the plainkit-opennamu package (Chromium through Playwright).

NAMU_BASE=http://<lan-ip>:18208 python opennamu_test.py <mode> [args]
Use a LAN address (not localhost) so the page is not a secure context, like http://NAS-IP.
Modes: login USER PW | badpw USER | edit USER PW TITLE TEXT | view TITLE | search WORD | register USER PW |
       anonedit TITLE TEXT | upload USER PW FILE NAME | chpw USER OLD NEW | shot USER PW PATH OUT
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("NAMU_BASE", "http://127.0.0.1:18208").rstrip("/")
WAIT = int(os.environ.get("NAMU_WAIT", "30000"))


def text(pg):
    return pg.evaluate("document.body.innerText")


def login(pg, user, pw):
    pg.goto(BASE + "/login", wait_until="load")
    pg.fill("form:has(input[name=password]) input[name=id]", user)
    pg.fill("form:has(input[name=password]) input[name=password]", pw)
    with pg.expect_navigation(wait_until="load"):
        pg.click("form:has(input[name=password]) button[type=submit]")
    return pg.url


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={"width": 1280, "height": 800})
        ctx.set_default_timeout(WAIT)
        pg = ctx.new_page()
        print("secure context:", end=" ")
        pg.goto(BASE + "/api/version", wait_until="load")
        print(pg.evaluate("window.isSecureContext"))
        if mode == "login":
            url = login(pg, args[0], args[1])
            pg.goto(BASE + "/user", wait_until="load")
            t = text(pg)
            print("after login:", url)
            print("user page:", " | ".join(l for l in t.splitlines() if l.strip())[:600])
        elif mode == "badpw":
            login(pg, args[0], "wrong-password-123")
            print("bad password page:", " | ".join(l for l in text(pg).splitlines() if l.strip())[-300:])
        elif mode == "edit":
            login(pg, args[0], args[1])
            pg.goto(BASE + "/edit/" + args[2], wait_until="load")
            pg.evaluate("""t => { const a = document.querySelector('textarea[name=content]'); a.value = t;
                a.dispatchEvent(new Event('input', {bubbles: true})); }""", args[3])
            with pg.expect_navigation(wait_until="load"):
                pg.click("#opennamu_save_button")
            print("after save:", pg.url)
            print("page:", " | ".join(l for l in text(pg).splitlines() if l.strip())[:800])
        elif mode == "view":
            pg.goto(BASE + "/w/" + args[0], wait_until="load")
            print("page:", " | ".join(l for l in text(pg).splitlines() if l.strip())[:800])
        elif mode == "search":
            pg.goto(BASE + ("/search_data/" if len(args) > 1 else "/search/") + args[0], wait_until="load")
            time.sleep(1)
            print("search:", " | ".join(l for l in text(pg).splitlines() if l.strip())[:800])
        elif mode == "register":
            pg.goto(BASE + "/register", wait_until="load")
            print("altcha widget on page:", pg.locator("altcha-widget").count())
            f = "form:has(input[name=password_check]) "
            pg.fill(f + "input[name=id]", args[0])
            pg.fill(f + "input[name=password]", args[1])
            pg.fill(f + "input[name=password_check]", args[1])
            with pg.expect_navigation(wait_until="load"):
                pg.click(f + "button[type=submit]")
            print("after register:", pg.url, " | ".join(l for l in text(pg).splitlines() if l.strip())[-200:])
            url = login(pg, args[0], args[1])
            print("login as new user:", url)
        elif mode == "anonedit":
            pg.goto(BASE + "/edit/" + args[0], wait_until="load")
            print("altcha widget on page:", pg.locator("altcha-widget").count())
            pg.evaluate("""t => { const a = document.querySelector('textarea[name=content]'); a.value = t; }""", args[1])
            with pg.expect_navigation(wait_until="load"):
                pg.click("#opennamu_save_button")
            print("after save:", pg.url, " | ".join(l for l in text(pg).splitlines() if l.strip())[:500])
        elif mode == "upload":
            login(pg, args[0], args[1])
            pg.goto(BASE + "/upload", wait_until="load")
            pg.set_input_files("input[name='f_data[]']", args[2])
            pg.fill("input[name=f_name]", args[3])
            with pg.expect_navigation(wait_until="load"):
                pg.click("#opennamu_save_button")
            print("after upload:", pg.url)
            print("page:", " | ".join(l for l in text(pg).splitlines() if l.strip())[:600])
            imgs = pg.evaluate("[...document.querySelectorAll('img')].map(i => i.src + ' ' + i.naturalWidth)")
            print("images:", imgs)
        elif mode == "chpw":
            login(pg, args[0], args[1])
            pg.goto(BASE + "/change/pw", wait_until="load")
            print(pg.evaluate("[...document.querySelectorAll('form')].map(f=>f.action+' :: '+[...f.querySelectorAll('input')].map(i=>i.name+':'+i.type).join(' ')).join('\\n')"))
            pw = pg.locator("form input[type=password]")
            n = pw.count()
            vals = [args[1], args[2], args[2]] if n == 3 else [args[2]] * n
            for i in range(n):
                pw.nth(i).fill(vals[i])
            with pg.expect_navigation(wait_until="load"):
                pg.locator("form button[type=submit], form #opennamu_save_button").last.click()
            print("after change:", pg.url, " | ".join(l for l in text(pg).splitlines() if l.strip())[-200:])
        elif mode == "shot":
            if args[0] != "-":
                login(pg, args[0], args[1])
            pg.goto(BASE + args[2], wait_until="load")
            time.sleep(2)
            pg.screenshot(path=args[3])
            print("saved", args[3])
        b.close()


if __name__ == "__main__":
    main()
