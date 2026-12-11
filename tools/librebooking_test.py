"""LibreBooking UI test. Usage: librebooking_test.py <step> <outdir> <admin_pw_file> [arg]
Steps: login_bad | login | look <path> | fields <path>
Base URL: LB_URL (default http://172.21.78.227:18114). Sessions in <outdir>/admin.json, <outdir>/mali.json.
Set NO_LOGIN=1 or AS_USER=1 for look / fields.
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ.get("LB_URL", "http://172.21.78.227:18114")
ADMIN_PW = open(pwfile, encoding="utf-8").read().strip()
USER_PW = "Mali-Rooms-2026"
os.makedirs(out, exist_ok=True)
AS, US = os.path.join(out, "admin.json"), os.path.join(out, "mali.json")


def dump(pg, name, n=60):
    time.sleep(1.5)
    print("url:", pg.url)
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:n])
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=False)


def fields(pg):
    print(pg.eval_on_selector_all(
        "input, select, textarea, button",
        "e => e.filter(x => x.offsetParent !== null).map(x => [x.tagName, x.type, x.name, x.id, (x.value||'').slice(0,30), (x.innerText||'').slice(0,30)])"))


def login(pg, user, pw):
    pg.goto(B + "/Web/index.php", wait_until="networkidle")
    pg.fill("#email", user)
    pg.fill("#password", pw)
    pg.click("button[name=login]")
    pg.wait_for_load_state("networkidle")


with sync_playwright() as p:
    b = p.chromium.launch()

    def ctx(state=None):
        return b.new_context(viewport={"width": 1366, "height": 860}, locale="en-US",
                             storage_state=state if state and os.path.exists(state) else None)

    def session():
        if os.environ.get("NO_LOGIN"):
            return ctx()
        return ctx(US if os.environ.get("AS_USER") else AS)

    if step == "login_bad":
        c = ctx(); pg = c.new_page()
        login(pg, "admin", "not-the-password")
        dump(pg, "login_bad", 30)

    elif step == "login":
        c = ctx(); pg = c.new_page()
        login(pg, "admin", ADMIN_PW)
        dump(pg, "after_login")
        c.storage_state(path=AS)

    elif step == "look":
        c = session(); pg = c.new_page()
        pg.goto(B + arg, wait_until="networkidle")
        dump(pg, "look_" + arg.strip("/").replace("/", "_").replace("?", "_").replace("=", "_")[:40], 80)

    elif step == "addresource":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/Web/admin/manage_resources.php", wait_until="networkidle")
        pg.get_by_role("button", name="Add Resource").first.click()
        time.sleep(1)
        pg.fill("#resourceName", "Meeting Room A")
        pg.select_option("#permissions", "1")
        pg.set_input_files("#resourceImageAdd", os.path.join(out, "login_bad.png"))
        pg.locator("button:visible").filter(has_text=re.compile(r"^\s*Add\s*$")).last.click()
        pg.wait_for_load_state("networkidle")
        dump(pg, "resource_added", 80)

    elif step == "adduser":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/Web/admin/manage_users.php", wait_until="networkidle")
        pg.click("#add-user"); time.sleep(1)
        pg.fill("#addUsername", "mali")
        pg.fill("#addEmail", "mali@example.com")
        pg.fill("#addFname", "Mali")
        pg.fill("#addLname", "Chai")
        pg.fill("#addPassword", USER_PW)
        pg.locator("#addUserForm button[type=submit]:visible, #addUserForm button.save:visible").first.click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        pg.goto(B + "/Web/admin/manage_users.php", wait_until="networkidle")
        dump(pg, "user_added", 80)

    elif step == "userlogin":
        c = ctx(); pg = c.new_page()
        login(pg, "mali", USER_PW)
        dump(pg, "user_dashboard", 40)
        c.storage_state(path=US)

    elif step == "userchecks":
        c = ctx(US); pg = c.new_page()
        # A signed-in user without admin rights is sent to the login page, which sends a
        # signed-in user back (upstream loop), so only the first response is checked.
        for path in ["/Web/admin/manage_users.php", "/Web/admin/manage_resources.php", "/Web/admin/manage_configuration.php"]:
            r = c.request.get(B + path, max_redirects=0)
            body = r.text()
            print(path, r.status, r.headers.get("location"), "| admin data in body:", "mali@example.com" in body or "resourceName" in body)
        pg.goto(B + "/Web/dashboard.php", wait_until="networkidle")
        print("dashboard still signed in as:", "Sign Out" in pg.locator("body").inner_text())

    elif step == "book":
        # arg: YYYY-MM-DD ; books 10:00-11:30 in Meeting Room A as mali
        c = ctx(US); pg = c.new_page()
        pg.goto(B + "/Web/reservation.php?rid=1&sid=1&rd=" + arg, wait_until="networkidle")
        pg.fill("#reservationTitle", "Team planning")
        pg.select_option("#BeginPeriod", "10:00:00")
        time.sleep(0.5)
        pg.select_option("#EndPeriod", "11:30:00")
        pg.fill("#description", "Quarterly planning with the sales team")
        pg.locator("button:visible").filter(has_text=re.compile(r"^\s*Create\s*$")).first.click()
        time.sleep(4)
        dump(pg, "booked", 40)

    elif step == "conflict":
        # arg: YYYY-MM-DD ; admin tries the same room at an overlapping time
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/Web/reservation.php?rid=1&sid=1&rd=" + arg, wait_until="networkidle")
        pg.fill("#reservationTitle", "Overlap test")
        pg.select_option("#BeginPeriod", "11:00:00")
        time.sleep(0.5)
        pg.select_option("#EndPeriod", "12:00:00")
        pg.locator("button:visible").filter(has_text=re.compile(r"^\s*Create\s*$")).first.click()
        time.sleep(4)
        dump(pg, "conflict", 40)

    elif step == "netcheck":
        # lists requests that leave the NAS while browsing the main pages as admin
        c = ctx(AS); pg = c.new_page()
        ext = set()
        pg.on("request", lambda r: ext.add(r.url.split("/")[2]) if not r.url.startswith(B) and r.url.startswith("http") else None)
        for path in ["/Web/dashboard.php", "/Web/schedule.php", "/Web/reservation.php?rid=1&sid=1", "/Web/admin/manage_resources.php",
                     "/Web/admin/manage_users.php", "/Web/admin/manage_announcements.php", "/Web/admin/manage_configuration.php", "/Web/calendar.php"]:
            pg.goto(B + path, wait_until="networkidle")
        print("external hosts:", sorted(ext))

    elif step == "clickfields":
        # arg: <path>|<button text>
        path, btn = arg.split("|", 1)
        c = session(); pg = c.new_page()
        pg.goto(B + path, wait_until="networkidle")
        for part in btn.split(">"):
            (pg.locator(part).first if part.startswith("#") else pg.get_by_text(part, exact=True).first).click(); time.sleep(1)
        time.sleep(1.5)
        fields(pg)
        dump(pg, "click_" + btn.replace(" ", "_"), 10)

    elif step == "fields":
        c = session(); pg = c.new_page()
        pg.goto(B + arg, wait_until="networkidle")
        time.sleep(1)
        print("url:", pg.url)
        fields(pg)

    b.close()
