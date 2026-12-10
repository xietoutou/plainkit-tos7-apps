"""CTFd functional test via LAN IP. Usage: ctfd_test.py <step> [outdir]"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18000"
ADMIN, EMAIL, PW = "admin", "admin@example.com", "Plainkit-Test-2026"
step = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "C:/Users/xieto/AppData/Local/Temp/claude/s/360152369167/scratchpad/ctfd"
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("response", lambda r: print("  resp", r.status, r.request.method, r.url) if r.request.method != "GET" else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, select:visible, textarea:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("id"), el.get_attribute("placeholder"))
        for bt in pg.locator("button:visible").all()[:20]:
            t = bt.inner_text().strip()
            if t:
                print("  btn", t[:40])
        pg.screenshot(path=f"{out}/{tag}.png")

    if step == "explore":
        pg.goto(BASE, wait_until="networkidle"); time.sleep(2)
        dump("explore")

    if step == "setup":
        pg.goto(BASE + "/setup", wait_until="networkidle"); time.sleep(1)
        pg.fill("#ctf_name", "NAS CTF Night"); pg.fill("#ctf_description", "A small CTF for friends on the home NAS")
        pg.screenshot(path=f"{out}/01-setup.png")
        for i in range(10):
            ins = pg.locator("input:visible, select:visible").all()
            names = [x.get_attribute("name") for x in ins]
            print("tab", i, names)
            if i == 1:
                print("  mode tab:", pg.locator(".tab-pane.active").inner_text()[:400].replace(chr(10), " | "))
                print("  html:", pg.locator(".tab-pane.active").inner_html()[:1500])
                if pg.get_by_text("User Mode").count():
                    pg.get_by_text("User Mode").first.click(); time.sleep(0.5)
            if "name" in names and "password" in names:
                pg.fill("input[name=name]:visible", ADMIN); pg.fill("input[name=email]:visible", EMAIL)
                pg.fill("input[name=password]:visible", PW)
                if pg.locator("input[name=confirm]:visible").count():
                    pg.fill("input[name=confirm]:visible", PW)
                pg.screenshot(path=f"{out}/02-setup-admin.png")
            nxt = pg.locator("button:visible", has_text="Next")
            if nxt.count():
                nxt.first.click(); time.sleep(1)
            else:
                break
        btns = [x.inner_text().strip() for x in pg.locator("button:visible").all()]
        print("final buttons", btns)
        pg.locator("input[name=_submit]:visible").click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        dump("after_setup", 800)

    def login(user, pw):
        pg.goto(BASE + "/login", wait_until="networkidle")
        pg.fill("input[name=name]", user); pg.fill("input[name=password]", pw)
        pg.locator("input[type=submit], button[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
        print("logged in as", user, "->", pg.url)

    if step == "newchal":
        login(ADMIN, PW)
        pg.goto(BASE + "/admin/challenges/new", wait_until="networkidle"); time.sleep(2)
        pg.fill("input[name=name]", "Warm-up: find the flag"); pg.fill("input[name=category]", "Basics")
        pg.fill("input[name=value]", "100")
        pg.get_by_role("button", name="Create", exact=True).click(); time.sleep(2)
        pg.fill("input[name=flag]", "flag{hello_nas}")
        pg.select_option("select[name=state]", "visible")
        pg.screenshot(path=f"{out}/03-new-challenge.png")
        pg.get_by_role("button", name="Finish", exact=True).click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        print("after finish", pg.url)
        pg.goto(BASE + "/admin/challenges", wait_until="networkidle"); time.sleep(1)
        body = pg.inner_text("body"); i = body.find("Warm-up"); print(body[i-50:i+120])

    if step == "player":
        pg.goto(BASE + "/register", wait_until="networkidle")
        pg.fill("input[name=name]", "player1"); pg.fill("input[name=email]", "player1@example.com"); pg.fill("input[name=password]", PW)
        pg.locator("button[type=submit], input[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
        print("after register", pg.url)
        if "/team" in pg.url:
            pg.goto(BASE + "/teams/new", wait_until="networkidle")
            pg.fill("input[name=name]", "Blue Team"); pg.fill("input[name=password]", "team-pass-2026")
            pg.locator("button[type=submit], input[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
            print("after team", pg.url)
        pg.goto(BASE + "/challenges", wait_until="networkidle"); time.sleep(2)
        pg.get_by_text("Warm-up: find the flag").first.click(); time.sleep(1.5)
        pg.fill("#challenge-input", "flag{hello_nas}")
        pg.locator("#challenge-submit").click(); time.sleep(2)
        pg.screenshot(path=f"{out}/04-solve.png")
        print("result:", pg.locator(".notification-row, #result-notification, .alert").first.inner_text()[:100] if pg.locator(".notification-row, #result-notification, .alert").count() else pg.inner_text("body")[-300:])
        pg.keyboard.press("Escape"); time.sleep(1)
        pg.goto(BASE + "/scoreboard", wait_until="networkidle"); time.sleep(2)
        body = pg.inner_text("body"); i = body.find("Scoreboard"); print(body[i:i+300])
        pg.screenshot(path=f"{out}/05-scoreboard.png")

    if step == "verify":   # after reinstall: data and accounts kept
        login("player1", PW)
        pg.goto(BASE + "/scoreboard", wait_until="networkidle"); time.sleep(2)
        body = pg.inner_text("body"); i = body.find("Place"); print(body[i:i+120])
        login(ADMIN, PW)
        pg.goto(BASE + "/admin/challenges", wait_until="networkidle"); time.sleep(1)
        print("challenge kept:", "Warm-up" in pg.inner_text("body"))

    print("console errors:", errs[:5])
    b.close()
