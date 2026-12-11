"""Leantime functional test via LAN IP.
Usage: leantime_test.py <step> <outdir> [sample-file]
Steps:
  setup   run the installer (first visitor) and the 4-step account onboarding, screenshots
  use     create a project, a to-do with a description, upload a file to the project, screenshots
  check   after reinstall: sign in from scratch, project, to-do and file still there
"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18088"
step, out = sys.argv[1], sys.argv[2]
EMAIL, PW = "admin@example.com", "NasLean2026!x"
os.makedirs(out, exist_ok=True)
STATE = os.path.join(out, "session.json")


def lines(pg, a=0, b=60):
    return [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()][a:b]


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
                        storage_state=STATE if os.path.exists(STATE) and step == "use" else None)
    pg = ctx.new_page()

    def submit(page, name):
        page.locator(f"input[type=submit][name={name}]:visible").last.click()
        page.wait_for_load_state("networkidle"); time.sleep(2)

    def dismiss(page):
        """Leantime shows a one-time feature tour dialog on several pages."""
        time.sleep(2)
        tour = page.get_by_text("I'll explore on my own")
        if tour.count() and tour.first.is_visible():
            tour.first.click(); time.sleep(1)
            print("  dismissed tour dialog on", page.url)

    if step == "setup":
        pg.goto(BASE + "/", wait_until="networkidle")
        print("first visit ->", pg.url)
        pg.fill("input[name=email]", EMAIL); pg.fill("input[name=firstname]", "NAS")
        pg.fill("input[name=lastname]", "Admin"); pg.fill("input[name=company]", "Home Lab")
        pg.screenshot(path=f"{out}/01-install.png")
        pg.locator("input[name=installAction]").click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        print("after install ->", pg.url)
        pg.fill("input[name=jobTitle]", "Administrator"); pg.fill("input[name=password]", PW)
        pg.screenshot(path=f"{out}/02-account.png")
        for _ in range(5):
            if "/auth/userInvite" not in pg.url:
                break
            submit(pg, "createAccount")
        print("after onboarding ->", pg.url)
        pg.screenshot(path=f"{out}/03-dashboard.png")
        ctx.storage_state(path=STATE)

    if step == "use":
        # 0. first-login welcome dialog asks for a first task
        pg.goto(BASE + "/dashboard/home", wait_until="networkidle"); time.sleep(2)
        if pg.locator("#firstTask:visible").count():
            pg.fill("#firstTask", "Copy family photos to the new NAS")
            pg.screenshot(path=f"{out}/x-welcome.png")
            pg.get_by_text("Let's go").click(); pg.wait_for_load_state("networkidle"); time.sleep(3); dismiss(pg)
            print("welcome task ->", pg.url)
        # 1. project
        pg.goto(BASE + "/projects/newProject", wait_until="networkidle")
        dismiss(pg)
        pg.fill("input#name", "NAS migration")
        pg.locator("input[type=submit][name=save]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        print("project ->", pg.url)
        dismiss(pg)
        # 2. to-do in the current project (the form opens as a dialog on the board)
        pg.goto(BASE + "/tickets/showKanban", wait_until="networkidle"); dismiss(pg)
        pg.evaluate("location.hash = '#/tickets/newTicket'"); time.sleep(4)
        pg.locator("input[name=headline]:visible").first.fill("Set up nightly backup")
        pg.locator("textarea[name=description]").first.evaluate(
            "(e, v) => { if (window.tinymce && tinymce.get(e.id)) tinymce.get(e.id).setContent(v); else e.value = v; }",
            "<p>Back up /Volume1/photos to the USB drive every night at 02:00.</p>")
        submit(pg, "saveTicket")
        print("ticket ->", pg.url, [l for l in lines(pg, 0, 80) if "saved" in l.lower() or "success" in l.lower()][:3])
        # 3. file upload
        pg.goto(BASE + "/files/showAll", wait_until="networkidle"); dismiss(pg)
        pg.locator("input[name=file]").set_input_files(sys.argv[3])
        pg.locator("input[type=submit][name=upload]").click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        print("files:", [l for l in lines(pg, 0, 120) if "." in l and len(l) < 60][:8])
        pg.screenshot(path=f"{out}/06-files.png")
        pg.goto(BASE + "/tickets/showKanban", wait_until="networkidle"); dismiss(pg); time.sleep(1)
        print("kanban has todo:", "Set up nightly backup" in pg.locator("body").inner_text())
        pg.screenshot(path=f"{out}/04-kanban.png")
        pg.goto(BASE + "/dashboard/show", wait_until="networkidle"); dismiss(pg); time.sleep(1)
        pg.screenshot(path=f"{out}/05-project.png")
        ctx.storage_state(path=STATE)

    if step == "check":
        pg.goto(BASE + "/auth/login", wait_until="networkidle")
        print("login inputs:", pg.eval_on_selector_all("input", "e=>e.filter(x=>x.type!=='hidden').map(x=>x.name+'|'+x.type)"))
        pg.fill("input[name=username]", EMAIL); pg.fill("input[name=password]", PW)
        pg.locator("input[type=submit], button[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        print("login ->", pg.url)
        pg.goto(BASE + "/projects/showMy", wait_until="networkidle"); time.sleep(2)
        print("project listed:", "NAS migration" in pg.locator("body").inner_text())
        pg.goto(BASE + "/tickets/showAll", wait_until="networkidle"); time.sleep(3)
        t = pg.locator("body").inner_text()
        print("todos listed:", "Set up nightly backup" in t)
        pg.goto(BASE + "/dashboard/home", wait_until="networkidle"); time.sleep(3)
        print("welcome task on home:", "Copy family photos" in pg.locator("body").inner_text())
        pg.goto(BASE + "/files/showAll", wait_until="networkidle"); time.sleep(2)
        links = [a.get_attribute("href") for a in pg.locator("a").all() if "/files/get" in (a.get_attribute("href") or "")]
        print("file links:", links[:3])
        if links:
            r = ctx.request.get(links[0] if links[0].startswith("http") else BASE + links[0])
            print("download:", r.status, len(r.body()))
        pg.screenshot(path=f"{out}/07-after-reinstall.png")

    b.close()
