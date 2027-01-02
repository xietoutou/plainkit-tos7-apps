"""TimeTracker UI test. Usage: timetracker_test.py <step> <outdir> <admin_pw_file> [arg]
Steps: login_bad | login | client | project | manual | adduser | userlogin | userchecks | look <path>
Base URL: TT_URL (default http://172.21.78.227:18113). Sessions in <outdir>/admin.json, <outdir>/mali.json.
Set NO_LOGIN=1 or AS_USER=1 for look.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ.get("TT_URL", "http://172.21.78.227:18113")
ADMIN_PW = open(pwfile, encoding="utf-8").read().strip()
USER_PW = "Mali-Hours-2026"
os.makedirs(out, exist_ok=True)
AS, US = os.path.join(out, "admin.json"), os.path.join(out, "mali.json")


def dump(pg, name, n=60):
    time.sleep(1.5)
    skip = pg.get_by_role("button", name="Skip Tour")
    if skip.count() and skip.first.is_visible():
        skip.first.click(); time.sleep(1)
    print("url:", pg.url)
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:n])
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=False)


def login(pg, user, pw):
    pg.goto(B + "/login", wait_until="networkidle")
    pg.fill("#username", user)
    pg.fill("#password", pw)
    pg.click("form[action*='login'] button[type=submit]")
    pg.wait_for_load_state("networkidle")


def pick(pg, select_sel, word):
    opts = pg.eval_on_selector_all(select_sel + " option", "e => e.map(o => [o.value, o.textContent.trim()])")
    print(select_sel, "options:", opts)
    if not opts:
        return  # single choice is rendered as a hidden input
    val = [v for v, t in opts if word in t][0]
    pg.eval_on_selector(select_sel, "(s, v) => { s.value = v; s.dispatchEvent(new Event('change', {bubbles: true})); }", val)


def submit(pg, form_sel="main form"):
    pg.locator(form_sel).locator("button[type=submit]:visible").first.click()
    pg.wait_for_load_state("networkidle")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe")

    def ctx(state=None):
        return b.new_context(viewport={"width": 1366, "height": 860}, locale="en-US",
                             storage_state=state if state and os.path.exists(state) else None)

    if step == "login_bad":
        c = ctx(); pg = c.new_page()
        login(pg, "admin", "not-the-password")
        dump(pg, "login_bad", 20)
        login(pg, "stranger", "Stranger-2026x")
        dump(pg, "login_stranger", 20)

    elif step == "login":
        c = ctx(); pg = c.new_page()
        login(pg, "admin", ADMIN_PW)
        dump(pg, "after_login")
        c.storage_state(path=AS)

    elif step == "client":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/clients/create", wait_until="networkidle")
        pg.fill("input[name=name]", "Riverside Bakery")
        pg.fill("input[name=email]", "orders@riverside.example")
        if pg.locator("input[name=default_hourly_rate]").count():
            pg.fill("input[name=default_hourly_rate]", "45")
        submit(pg, "form:has(input[name=name])")
        dump(pg, "client_created")

    elif step == "project":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/projects/create", wait_until="networkidle")
        pg.fill("input[name=name]", "Website redesign")
        pick(pg, "select[name=client_id]", "Riverside")
        submit(pg, "form:has(input[name=name])")
        dump(pg, "project_created")

    elif step == "manual":
        st = US if os.environ.get("AS_USER") else AS
        c = ctx(st); pg = c.new_page()
        pg.goto(B + "/timer/manual", wait_until="networkidle")
        pick(pg, "select[name=project_id]", "Website")
        day = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400))  # yesterday in UTC
        # date/time pickers and the notes editor keep their values in hidden fields
        vals = {"start_date": day, "end_date": day, "start_time": arg or "09:00",
                "end_time": "16:15" if arg else "11:30",
                "notes": "Photos for the product page" if arg else "Homepage layout and menu"}
        pg.eval_on_selector("form:has(select[name=project_id]:visible)", """(f, v) => {
            for (const [k, x] of Object.entries(v)) { const el = f.querySelector('[name=' + k + ']'); el.value = x; } }""", vals)
        submit(pg, "form:has(select[name=project_id]:visible)")
        print("after save:", pg.url)
        pg.goto(B + "/dashboard", wait_until="networkidle")
        dump(pg, "manual_saved")

    elif step == "adduser":
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/admin/users/create", wait_until="networkidle")
        pg.fill("input[name=username]", "mali")
        pg.fill("input[name=default_password]", USER_PW)
        if pg.locator("input[name=force_password_change]").is_checked():
            pg.locator("input[name=force_password_change]").uncheck()
        print("roles:", pg.locator("select[name=role] option").all_inner_texts())
        dump(pg, "user_form")
        submit(pg, "form:has(input[name=username])")
        dump(pg, "user_created")

    elif step == "setrole":  # arg: role name (manager/user/viewer); mali is user id 2
        c = ctx(AS); pg = c.new_page()
        pg.goto(B + "/admin/users/2/edit", wait_until="networkidle")
        pg.select_option("select[name=role]", arg or "manager")
        submit(pg, "form:has(input[name=username])")
        dump(pg, "role_saved", 20)

    elif step == "userlogin":
        c = ctx(); pg = c.new_page()
        login(pg, "mali", USER_PW)
        dump(pg, "mali_login")
        c.storage_state(path=US)

    elif step == "userchecks":
        c = ctx(US); pg = c.new_page()
        for path in ["/admin", "/admin/users", "/admin/settings"]:
            r = pg.goto(B + path, wait_until="networkidle")
            print(path, "->", r.status, pg.url)

    elif step == "look":
        st = None if os.environ.get("NO_LOGIN") else US if os.environ.get("AS_USER") else AS
        c = ctx(st); pg = c.new_page()
        pg.goto(B + arg, wait_until="networkidle")
        dump(pg, "look_" + (arg.strip("/").replace("/", "_")[:40] or "root"), 80)

    b.close()
