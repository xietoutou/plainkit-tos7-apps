"""Tududi functional test via LAN IP. Usage: tududi_test.py <step> [outdir]"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:13002"
EMAIL, PW = "admin@tududi.local", "Plainkit-Test-2026"
step = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "C:/Users/xieto/AppData/Local/Temp/claude/s/360152369167/scratchpad/tududi"
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("response", lambda r: print("  resp", r.status, r.request.method, r.url) if "/api/" in r.url and r.request.method != "GET" else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, select:visible, textarea:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        for bt in pg.locator("button:visible, a:visible").all()[:30]:
            t = bt.inner_text().strip()
            if t:
                print("  btn", t[:40], bt.get_attribute("href") or "")
        pg.screenshot(path=f"{out}/{tag}.png")

    if step == "explore":
        pg.goto(BASE, wait_until="networkidle"); time.sleep(2)
        dump("explore")

    def login(pw):
        pg.goto(BASE + "/login", wait_until="networkidle"); time.sleep(1)
        pg.fill("input[name=email]", EMAIL); pg.fill("input[name=password]", pw)
        pg.get_by_role("button", name="Login").click()
        try:
            pg.wait_for_url(lambda u: "/login" not in u, timeout=15000)
        except Exception:
            dump("login_failed", 800); print("console", errs[:8]); sys.exit(1)
        pg.wait_for_load_state("networkidle"); time.sleep(2)

    if step == "login":
        login(open(sys.argv[3]).read().strip() if len(sys.argv) > 3 else PW)
        dump("after_login", 2500)

    if step == "inbox":
        login(open(sys.argv[3]).read().strip())
        if pg.get_by_text("I'm done, let's start").is_visible():
            pg.get_by_text("I'm done, let's start").click(); time.sleep(1)
        pg.goto(BASE + "/inbox", wait_until="networkidle"); time.sleep(2)
        dump("inbox", 1500)

    if step == "work":
        login(open(sys.argv[3]).read().strip())
        if pg.get_by_text("I'm done, let's start").is_visible():
            pg.get_by_text("I'm done, let's start").click(); time.sleep(1)
        pg.goto(BASE + "/inbox", wait_until="networkidle"); time.sleep(2)
        box = pg.locator("[data-testid=quick-capture-input]")
        for t in ["Check the weekly backup report", "Replace the old hard drive", "Update apps in the App Center"]:
            box.fill(t); box.press("Enter"); time.sleep(1.5)
        pg.get_by_role("button", name="Project").click(); time.sleep(1)
        pg.fill("input[name=name]", "NAS upkeep"); pg.fill("textarea[name=description]", "Keep the home NAS healthy")
        btns = [x.inner_text().strip() for x in pg.locator("button:visible").all()]; print("modal buttons", btns[-8:])
        pg.locator("button:visible").filter(has_text=__import__("re").compile("^(Save|Create)")).last.click(); time.sleep(2)
        pg.screenshot(path=f"{out}/02-inbox.png")
        body = pg.inner_text("body"); i = body.find("Enter saves"); print(body[i:i+800])
        pg.goto(BASE + "/projects", wait_until="networkidle"); time.sleep(2)
        body = pg.inner_text("body"); i = body.find("v2.1.7"); print("PROJECTS:", body[i:i+600])
        pg.screenshot(path=f"{out}/03-projects.png")

    if step == "profile":
        login(open(sys.argv[3]).read().strip())
        pg.goto(BASE + "/profile", wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Security").click(); time.sleep(2)
        body = pg.inner_text("body"); i = body.find("Account & Preferences"); print(body[i-100:i+1200])
        for j, el in enumerate(pg.locator("input:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        print([x.inner_text().strip() for x in pg.locator("button:visible").all()][-12:])
        pg.screenshot(path=f"{out}/security.png")

    if step == "chpw":   # change admin password from the generated one to PW
        login(open(sys.argv[3]).read().strip())
        pg.goto(BASE + "/profile", wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Security").click(); time.sleep(2)
        pg.fill("input[name=currentPassword]", open(sys.argv[3]).read().strip())
        pg.fill("input[name=newPassword]", PW); pg.fill("input[name=confirmPassword]", PW)
        pg.get_by_role("button", name="Save Changes").click(); time.sleep(3)
        pg.screenshot(path=f"{out}/chpw.png")

    if step == "loginpw":   # login with the changed password, then show tasks
        login(PW)
        pg.goto(BASE + "/inbox", wait_until="networkidle"); time.sleep(2)
        body = pg.inner_text("body"); i = body.find("RECENTLY CAPTURED"); print(body[i:i+300])
        pg.goto(BASE + "/projects", wait_until="networkidle"); time.sleep(2)
        print("project kept:", "NAS upkeep" in pg.inner_text("body"))

    print("console errors:", errs[:5])
    b.close()
