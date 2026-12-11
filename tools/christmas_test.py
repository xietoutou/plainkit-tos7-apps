"""Christmas Community UI test. Usage: christmas_test.py <step> <outdir> <admin_pw_file> [arg]
Steps: login_bad | login | additems | adduser | confirm | pledge | adminview | look <path>
Base URL: CC_URL (default http://172.21.78.227:18112). Sessions in <outdir>/admin.json, <outdir>/bob.json.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ.get("CC_URL", "http://172.21.78.227:18112")
ADMIN_PW = open(pwfile, encoding="utf-8").read().strip()
BOB_PW = "Bob-Gifts-2026"
os.makedirs(out, exist_ok=True)
AS, BS = os.path.join(out, "admin.json"), os.path.join(out, "bob.json")
LINK = os.path.join(out, "signup_link.txt")


def dump(pg, name):
    time.sleep(1.5)
    print("url:", pg.url)
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:60])
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=False)


def login(pg, user, pw):
    pg.goto(B + "/login", wait_until="networkidle")
    pg.fill("input[name=username]", user)
    pg.fill("input[name=password]", pw)
    pg.click("input[type=submit]")
    pg.wait_for_load_state("networkidle")


with sync_playwright() as p:
    b = p.chromium.launch()

    def ctx(state=None):
        return b.new_context(viewport={"width": 1366, "height": 860}, locale="en-US",
                             storage_state=state if state and os.path.exists(state) else None)

    if step == "login_bad":
        c = ctx(); pg = c.new_page()
        login(pg, "admin", "not-the-password")
        dump(pg, "login_bad")
        pg.goto(B + "/admin-settings", wait_until="networkidle")
        print("admin-settings without login ->", pg.url)

    elif step == "login":
        c = ctx(); pg = c.new_page()
        login(pg, "admin", ADMIN_PW)
        dump(pg, "after_login")
        c.storage_state(path=AS)

    elif step == "additems":
        c = ctx(AS); pg = c.new_page()
        for item in ["Wool scarf, dark green", "Board game: Ticket to Ride",
                     "https://example.com/"]:
            pg.goto(B + "/wishlist/admin", wait_until="networkidle")
            pg.fill("input[name=itemUrlOrName]", item)
            pg.locator("#addWishlistItem input[type=submit]").first.click()
            pg.wait_for_load_state("networkidle")
        dump(pg, "admin_list")

    elif step == "adduser":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/admin-settings", wait_until="networkidle")
        pg.fill("input[name=newUserUsername]", "bob")
        pg.click("form[action$='admin-settings/add'] input[type=submit]")
        pg.wait_for_load_state("networkidle")
        href = pg.locator("a[href*='confirm-account/']").first.get_attribute("href")
        print("signup href:", href)
        open(LINK, "w").write(href)
        dump(pg, "user_edit")

    elif step == "confirm":
        c = ctx(); pg = c.new_page()
        href = open(LINK).read().strip()
        pg.goto(B + href if href.startswith("/") else href, wait_until="networkidle")
        dump(pg, "confirm_page")
        pg.fill("input[name=password]", BOB_PW)
        pg.click("input[type=submit]")
        pg.wait_for_load_state("networkidle")
        dump(pg, "after_confirm")
        c2 = ctx(); pg2 = c2.new_page()
        login(pg2, "bob", BOB_PW)
        dump(pg2, "bob_login")
        c2.storage_state(path=BS)

    elif step == "pledge":
        c = ctx(BS); pg = c.new_page()
        pg.goto(B + "/wishlist/admin", wait_until="networkidle")
        dump(pg, "bob_sees_admin")
        pg.locator("form[action*='/pledge/'] input[type=submit]").first.click()
        pg.wait_for_load_state("networkidle")
        dump(pg, "bob_pledged")

    elif step == "adminview":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/wishlist/admin", wait_until="networkidle")
        body = pg.locator("body").inner_text()
        print("admin sees 'bob' on own list:", "bob" in body.lower())
        print("admin sees 'pledged':", "pledged" in body.lower())
        dump(pg, "admin_own_list")
        pg.goto(B + "/wishlist/bob", wait_until="networkidle")
        dump(pg, "admin_sees_bob")

    elif step == "look":
        st = None if os.environ.get("NO_LOGIN") else BS if os.environ.get("AS_BOB") else AS
        c = ctx(st); pg = c.new_page()
        pg.goto(B + arg, wait_until="networkidle")
        dump(pg, "look_" + arg.strip("/").replace("/", "_")[:40] or "look_root")

    b.close()
