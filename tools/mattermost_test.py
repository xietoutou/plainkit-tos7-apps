"""Functional test for the Mattermost package.

usage: mattermost_test.py <base_url> <outdir> <step>
steps: setup - first account + onboarding, post with a file, open signup refused,
               second user joins with the invite link and sends a direct message,
               Site URL saved in the System Console
       check - after reinstall: log in, message, file, direct message and Site URL still there
"""
import sys, time
from playwright.sync_api import sync_playwright

BASE, OUT, STEP = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/") + "/", sys.argv[3]
ADMIN = ("admin@example.com", "admin", "Plainkit-Admin-2026!")
MEMBER = ("member@example.com", "member", "Plainkit-Member-2026!")
MSG = "Hello from the NAS: build server is back online"
DM = "Hi admin, member here. The invite link worked."
FILE = "release-notes.txt"
XHR = {"X-Requested-With": "XMLHttpRequest"}


def browser_choice(page):
    time.sleep(3)
    if page.get_by_text("View in Browser").count():
        page.get_by_text("View in Browser").first.click()
        time.sleep(3)


def signup(page, who, url):
    page.goto(url, wait_until="load")
    browser_choice(page)
    page.fill("#input_email", who[0])
    page.fill("#input_name", who[1])
    page.fill("#input_password-input", who[2])
    terms = page.locator("input[type=checkbox]")
    if terms.count():
        terms.first.check()
    page.get_by_role("button", name="Create account").click()
    time.sleep(8)


def login(page, who):
    page.goto(BASE + "/login", wait_until="load")
    browser_choice(page)
    page.fill("#input_loginId", who[1])
    page.fill("#input_password-input", who[2])
    page.keyboard.press("Enter")
    time.sleep(8)


def post(page, text, attach=None):
    overlay = page.locator("[data-cy=onboarding-task-list-overlay]")
    if overlay.count():
        overlay.first.click(force=True)
        time.sleep(1)
    page.keyboard.press("Escape")
    box = page.locator("#post_textbox")
    box.focus()
    if attach:
        page.locator("input[type=file]").first.set_input_files(attach)
        time.sleep(4)
    box.fill(text)
    page.keyboard.press("Enter")
    time.sleep(4)


import urllib.request
for _ in range(60):
    try:
        if urllib.request.urlopen(BASE + "/api/v4/system/ping", timeout=5).status == 200:
            break
    except Exception:
        pass
    time.sleep(3)

with sync_playwright() as p:
    b = p.chromium.launch()
    new = lambda: b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    if STEP == "setup":
        admin = new()
        signup(admin, ADMIN, BASE + "/")
        admin.screenshot(path=OUT + "01-onboarding.png")
        admin.fill("input[placeholder='Organization name']", "Home Team")
        admin.get_by_role("button", name="Continue").click(); time.sleep(4)
        for _ in range(6):
            if "/channels/" in admin.url:
                break
            btns = [t.strip() for t in admin.locator("button").all_inner_texts() if t.strip()]
            nxt = next((x for x in ("Finish setup", "Skip", "Continue") if x in btns), None)
            if nxt:
                admin.get_by_role("button", name=nxt, exact=True).first.click()
            time.sleep(5)
        print("after onboarding:", admin.url)
        assert "/channels/town-square" in admin.url
        team = "home-team"

        open(OUT + FILE, "w").write("Release 2.4: nightly backups moved to 02:00.\n")
        post(admin, MSG, OUT + FILE)
        body = admin.inner_text("body")
        print("message shown:", MSG in body, "file shown:", FILE in body)
        assert MSG in body and FILE in body
        admin.screenshot(path=OUT + "02-channel-with-file.png")

        anon = b.new_context().request.post(BASE + "/api/v4/users", headers=XHR,
                                            data={"email": "intruder@example.com", "username": "intruder", "password": "Plainkit-Intruder-2026!"})
        print("anonymous signup:", anon.status, anon.json().get("id"))
        assert anon.status == 403

        invite = admin.request.get(BASE + f"/api/v4/teams/name/{team}", headers=XHR).json()["invite_id"]
        member = new()
        signup(member, MEMBER, BASE + f"/signup_user_complete/?id={invite}")
        print("member landed on:", member.url)
        member.goto(BASE + f"/{team}/messages/@admin", wait_until="load"); time.sleep(6)
        post(member, DM)

        admin.goto(BASE + f"/{team}/messages/@member", wait_until="load"); time.sleep(6)
        seen = DM in admin.inner_text("body")
        print("admin sees direct message:", seen)
        admin.screenshot(path=OUT + "03-direct-message.png")
        assert seen

        admin.goto(BASE + "/admin_console/environment/web_server", wait_until="load"); time.sleep(6)
        site = admin.locator("input[id='ServiceSettings.SiteURL'], input#SiteURL, input[placeholder*='example.com']").first
        site.fill(BASE)
        admin.get_by_role("button", name="Save").first.click(); time.sleep(5)
        admin.screenshot(path=OUT + "04-site-url.png")
        cfg = admin.request.get(BASE + "/api/v4/config", headers=XHR).json()
        print("SiteURL saved:", cfg["ServiceSettings"]["SiteURL"])
        assert cfg["ServiceSettings"]["SiteURL"] == BASE
    elif STEP == "check":
        admin = new()
        login(admin, ADMIN)
        print("after login:", admin.url)
        team = "home-team"
        admin.goto(BASE + f"/{team}/channels/town-square", wait_until="load"); time.sleep(6)
        body = admin.inner_text("body")
        print("message kept:", MSG in body, "file kept:", FILE in body)
        admin.screenshot(path=OUT + "05-after-reinstall.png")
        assert MSG in body and FILE in body
        admin.goto(BASE + f"/{team}/messages/@member", wait_until="load"); time.sleep(6)
        print("direct message kept:", DM in admin.inner_text("body"))
        assert DM in admin.inner_text("body")
        cfg = admin.request.get(BASE + "/api/v4/config", headers=XHR).json()
        print("SiteURL kept:", cfg["ServiceSettings"]["SiteURL"])
        assert cfg["ServiceSettings"]["SiteURL"] == BASE
    b.close()
print("OK", STEP)
