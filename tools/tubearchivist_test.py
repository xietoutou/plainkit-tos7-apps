"""Functional test for the Tube Archivist package.

usage: tubearchivist_test.py <base_url> <outdir> <password_file> <step>
steps: setup  - default password refused, login, queue + download one video, play it
       check  - after reinstall: login still works and the video is still in the library
"""
import sys, time
from playwright.sync_api import sync_playwright

BASE, OUT, PWF, STEP = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/") + "/", sys.argv[3], sys.argv[4]
VIDEO = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
VID = "jNQXAC9IVRw"
pw = open(PWF).read().strip()


def login(page, password):
    page.goto(BASE + "/", wait_until="load"); time.sleep(3)
    page.fill("input[type=text]", "admin")
    page.fill("input[type=password]", password)
    page.keyboard.press("Enter"); time.sleep(5)
    return page.locator("input[type=password]").count() == 0


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if STEP == "setup":
        bad = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
        ok = login(bad, "verysecret")
        print("default password accepted:", ok)
        assert not ok
        bad.screenshot(path=OUT + "01-login.png")
        bad.close()
        assert login(page, pw), "login failed"
        page.goto(BASE + "/downloads/", wait_until="load"); time.sleep(3)
        page.mouse.click(1058, 260); time.sleep(2)
        page.fill("textarea[placeholder*='video, channel or playlist']", VIDEO)
        page.get_by_role("button", name="Add to queue").click()
        for _ in range(30):
            time.sleep(3)
            page.reload(wait_until="load"); time.sleep(2)
            if "me at the zoo" in page.inner_text("body").lower():
                break
        print("queued:", "me at the zoo" in page.inner_text("body").lower())
        page.screenshot(path=OUT + "02-queue.png")
        page.get_by_role("button", name="Download now").first.click()
        done = False
        for i in range(60):
            time.sleep(5)
            page.goto(BASE + "/", wait_until="load"); time.sleep(2)
            if "me at the zoo" in page.inner_text("body").lower():
                done = True
                break
        print("downloaded:", done)
        page.screenshot(path=OUT + "03-library.png")
        assert done
        page.goto(BASE + f"/video/{VID}/", wait_until="load"); time.sleep(4)
        dur = page.evaluate("""async () => { const v = document.querySelector('video'); if (!v) return -1;
            v.muted = true; try { await v.play(); } catch (e) { return 'err ' + e; }
            await new Promise(r => setTimeout(r, 4000)); return v.currentTime; }""")
        print("playback currentTime:", dur)
        page.screenshot(path=OUT + "04-player.png")
        assert isinstance(dur, (int, float)) and dur > 1
    elif STEP == "check":
        assert login(page, pw), "login failed after reinstall"
        page.goto(BASE + "/", wait_until="load"); time.sleep(3)
        has = "me at the zoo" in page.inner_text("body").lower()
        print("video still in library:", has)
        page.screenshot(path=OUT + "05-after-reinstall.png")
        assert has
    b.close()
print("OK", STEP)
