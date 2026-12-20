"""Browser test for the plainkit-kolibri package (Chromium through Playwright).

KOL_BASE=http://<lan-ip>:18209 python kolibri_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes: login USER PW | badpw USER | look USER PW PATH | html5 USER PW | signup USER PW | chpw USER OLD NEW |
       guest | shot USER PW PATH OUT
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("KOL_BASE", "http://127.0.0.1:18209").rstrip("/")
WAIT = int(os.environ.get("KOL_WAIT", "60000"))


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def login(pg, user, pw):
    pg.goto(BASE + "/en/auth/#/signin", wait_until="networkidle")
    pg.get_by_label("Username").fill(user)
    pg.get_by_role("button", name="Next").click()
    pg.get_by_label("Password").fill(pw)
    pg.get_by_role("button", name="Sign in").click()
    try:
        pg.wait_for_url(lambda u: "/auth/" not in u, timeout=20000)
    except Exception:
        pass
    pg.wait_for_load_state("networkidle")
    time.sleep(1)
    return pg.url


def close_welcome(pg):
    """The learn page greets an admin with a 'Welcome to Kolibri!' dialog the first time."""
    btn = pg.locator("#modal-window").get_by_role("button", name="Continue")
    if btn.count():
        btn.first.click()
        time.sleep(1)
        print("closed welcome dialog")


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={"width": 1280, "height": 800})
        ctx.set_default_timeout(WAIT)
        pg = ctx.new_page()
        hosts = set()
        pg.on("request", lambda r: hosts.add(r.url.split("/")[2]))
        if mode == "login":
            print("after login:", login(pg, args[0], args[1]))
            print("page:", text(pg)[:400])
        elif mode == "badpw":
            print("after login:", login(pg, args[0], "wrong-password-123"))
            try:
                pg.get_by_text("Incorrect password").wait_for()
            except Exception:
                pass
            print("page:", text(pg)[:300])
        elif mode == "look":
            if args[0] != "-":
                login(pg, args[0], args[1])
            pg.goto(BASE + args[2], wait_until="networkidle")
            time.sleep(2)
            print(pg.url)
            print("page:", text(pg)[:1500])
        elif mode == "html5":
            login(pg, args[0], args[1])
            pg.goto(BASE + "/en/learn/#/library", wait_until="networkidle")
            time.sleep(2)
            close_welcome(pg)
            pg.locator("a[href*='#/topics/']").first.click()
            pg.wait_for_load_state("networkidle")
            time.sleep(2)
            print("channel page:", pg.url)
            pg.locator("a[href*='#/topics/c/']").first.click()
            pg.wait_for_load_state("networkidle")
            for _ in range(WAIT // 1000):
                if any(":18210" in f.url for f in pg.frames):
                    break
                time.sleep(1)
            time.sleep(3)
            print("resource page:", pg.url)
            if len(args) > 2:
                pg.screenshot(path=args[2])
            print("iframes:", pg.evaluate("Array.from(document.querySelectorAll('iframe')).map(f => f.src)"))
            frames = [f.url for f in pg.frames]
            print("frames:", frames)
            for f in pg.frames:
                if ":18210" in f.url:
                    try:
                        body = f.evaluate("document.body ? document.body.innerText.slice(0, 200) : ''")
                    except Exception as e:
                        body = "eval error " + str(e)[:100]
                    print("zip frame text:", body.replace("\n", " | ")[:200])
        elif mode == "signup":
            pg.goto(BASE + "/en/auth/#/signin", wait_until="networkidle")
            pg.get_by_text("Create an account").first.click()
            pg.wait_for_load_state("networkidle")
            time.sleep(1)
            print("signup page:", pg.url, text(pg)[:300])
            pg.get_by_label("Full name").fill(args[0].capitalize() + " Test")
            pg.get_by_label("Username").fill(args[0])
            pg.get_by_label("Password", exact=True).fill(args[1])
            pg.get_by_label("Re-enter password").fill(args[1])
            pg.get_by_role("button", name="Continue").click()
            time.sleep(2)
            print("step 2:", text(pg)[:300])
            btn = pg.get_by_role("button", name="Finish")
            if btn.count():
                btn.click()
            pg.wait_for_load_state("networkidle")
            time.sleep(3)
            print("after signup:", pg.url, text(pg)[:300])
            pg.goto(BASE + "/en/facility/", wait_until="networkidle")
            time.sleep(2)
            print("facility page as new user:", pg.url, text(pg)[:200])
        elif mode == "chpw":
            login(pg, args[0], args[1])
            pg.goto(BASE + "/en/profile/#/", wait_until="networkidle")
            time.sleep(2)
            pg.get_by_text("Change password").first.click()
            time.sleep(1)
            print("dialog:", pg.locator("#modal-window").inner_text().replace("\n", " | ")[:300])
            pw_inputs = pg.locator("#modal-window input[type=password]")
            print("password inputs:", pw_inputs.count())
            if pw_inputs.count() == 3:
                pw_inputs.nth(0).fill(args[1])
            pw_inputs.nth(pw_inputs.count() - 2).fill(args[2])
            pw_inputs.nth(pw_inputs.count() - 1).fill(args[2])
            pg.locator("#modal-window").get_by_role("button").filter(has_text="Update").or_(
                pg.locator("#modal-window").get_by_role("button").filter(has_text="Save")).first.click()
            try:
                pg.get_by_text("Your password has been changed").wait_for()
            except Exception:
                pass
            print("after change:", text(pg)[:300])
        elif mode == "guest":
            pg.goto(BASE + "/en/auth/#/signin", wait_until="networkidle")
            pg.get_by_text("Explore without account").click()
            pg.wait_for_load_state("networkidle")
            time.sleep(3)
            print("guest page:", pg.url, text(pg)[:400])
        elif mode == "shot":
            if args[0] != "-":
                login(pg, args[0], args[1])
            pg.goto(BASE + args[2], wait_until="networkidle")
            time.sleep(3)
            close_welcome(pg)
            pg.screenshot(path=args[3])
            print("saved", args[3])
        print("hosts:", sorted(hosts))
        b.close()


if __name__ == "__main__":
    main()
