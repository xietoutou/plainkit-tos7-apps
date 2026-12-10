"""Sportarr functional test via LAN IP. Usage: sport_test.py <step> [outdir]"""
import sys, json, time
from playwright.sync_api import sync_playwright
BASE = "http://172.21.78.227:11867"
PW = "Plainkit-Test-2026"
step = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "C:/Users/xieto/AppData/Local/Temp/claude/s/360152369167/scratchpad/sport"
import os; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); ST = out + "/state.json"
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US", storage_state=ST if os.path.exists(ST) and step != "fresh" else None)
    pg = ctx.new_page()
    errs = []; pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    if step == "explore":
        pg.goto(BASE, wait_until="networkidle"); time.sleep(3)
        print("URL", pg.url); print(pg.inner_text("body")[:1500])
        pg.screenshot(path=f"{out}/explore.png")
    if step == "wiz":
        pg.goto(BASE, wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Get started").click(); time.sleep(1.5)
        dlg = pg.locator("div.fixed").filter(has_text="Welcome").last
        print(pg.inner_text("body")[-1500:])
        for i, el in enumerate(pg.locator("input, select").all()):
            print(i, el.get_attribute("type"), el.get_attribute("placeholder"), el.get_attribute("name"), el.is_visible())
        pg.screenshot(path=f"{out}/wiz2.png")
    if step == "wiz2":
        pg.goto(BASE, wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Get started").click(); time.sleep(1.5)
        pg.get_by_text("Forms (login page)").click(); time.sleep(1)
        def dump(tag):
            body = pg.inner_text("body"); i = body.find("9" + chr(10))
            print("=====", tag); print(body[i:i+1400])
            for j, el in enumerate(pg.locator("input:visible, select:visible, textarea:visible").all()):
                print("  in", j, el.get_attribute("type"), el.get_attribute("placeholder"), el.input_value()[:60])
            pg.screenshot(path=f"{out}/{tag}.png")
        dump("s2")
        ins = pg.locator("input:visible")
        ins.nth(1).fill("admin"); ins.nth(2).fill(PW)
        pg.get_by_role("button", name="Save & Next").click(); time.sleep(2)
        dump("s3")
    def dump(tag, n=1500):
        body = pg.inner_text("body"); print("=====", tag, pg.url); print(body[:n])
        for j, el in enumerate(pg.locator("input:visible, select:visible, textarea:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("placeholder"), el.input_value()[:60])
        pg.screenshot(path=f"{out}/{tag}.png")
    def login():
        pg.goto(BASE, wait_until="networkidle"); time.sleep(1)
        if "/login" in pg.url:
            ins = pg.locator("input:visible"); ins.nth(0).fill("admin"); ins.nth(1).fill(PW)
            pg.get_by_role("button", name="Sign In").click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
            try: pg.wait_for_url(lambda u: "/login" not in u, timeout=15000)
            except Exception: pass
            if "/login" in pg.url: print("LOGIN FAILED", pg.inner_text("body")[:300]); sys.exit(1)
            ctx.storage_state(path=ST)
        if pg.get_by_text("Skip all steps").is_visible():
            pg.get_by_text("Skip all steps").click(); time.sleep(1)
    if step == "login":
        login(); dump("after_login", 2500)
    if step == "goto":
        login(); pg.goto(BASE + sys.argv[3], wait_until="networkidle"); time.sleep(2); dump("goto", 3000)
    if step == "links":
        login()
        for a in pg.locator("a").all():
            print(a.inner_text().strip()[:30], a.get_attribute("href"))
    if step == "root":
        login(); print("after login", pg.url); pg.goto(BASE + "/settings/mediamanagement", wait_until="networkidle"); time.sleep(2); print("now", pg.url)
        pg.get_by_role("button", name="Add Root Folder").click(); time.sleep(1.5)
        dump("root1", 200)
        body = pg.inner_text("body"); i = body.find("Add Root Folder", body.find("Add Root Folder") + 5); print(body[i-200:i+1500])
    if step == "addroot":
        login(); pg.goto(BASE + "/settings/mediamanagement", wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Add Root Folder").click(); time.sleep(1)
        pg.locator("input[placeholder^='/data/sportarr']").fill(sys.argv[3])
        pg.get_by_role("button", name="Add Folder").click(); time.sleep(3)
        body = pg.inner_text("body"); i = body.find("Root Folders"); print(body[i:i+600])
        pg.screenshot(path=f"{out}/addroot.png")
    if step == "setup":   # fresh install: wizard Secure step -> login -> root folder
        pg.goto(BASE, wait_until="networkidle"); time.sleep(2)
        pg.screenshot(path=f"{out}/01-welcome.png")
        pg.get_by_role("button", name="Get started").click(); time.sleep(1.5)
        pg.get_by_text("Forms (login page)").click(); time.sleep(1)
        ins = pg.locator("input:visible"); ins.nth(1).fill("admin"); ins.nth(2).fill(PW)
        pg.screenshot(path=f"{out}/02-secure.png")
        pg.get_by_role("button", name="Save & Next").click(); time.sleep(2)
        ctx.clear_cookies(); login(); print("logged in", pg.url)
        pg.goto(BASE + "/settings/mediamanagement", wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Add Root Folder").click(); time.sleep(1)
        pg.locator("input[placeholder^='/data/sportarr']").fill("/sports")
        pg.get_by_role("button", name="Add Folder").click(); time.sleep(3)
        body = pg.inner_text("body"); i = body.find("Root Folders"); print(body[i:i+300])
        pg.screenshot(path=f"{out}/03-root.png")
    if step == "league":
        login(); pg.goto(BASE + "/add-league/search", wait_until="networkidle"); time.sleep(2)
        pg.locator("input:visible").first.fill("English Premier League"); time.sleep(2)
        pg.locator("xpath=//*[normalize-space(text())='English Premier League']/ancestor::*[.//button[normalize-space()='Add to Library']][1]//button[normalize-space()='Add to Library']").click(); time.sleep(3)
        pg.get_by_text("Arsenal", exact=True).first.click(); pg.get_by_text("Liverpool", exact=True).first.click(); time.sleep(1)
        pg.screenshot(path=f"{out}/04-add-league.png")
        pg.get_by_role("button", name="Add to Library").last.click(); time.sleep(5)
        pg.goto(BASE + "/leagues", wait_until="networkidle"); time.sleep(5)
        body = pg.inner_text("body"); i = body.find("Total Leagues"); print(body[i:i+700])
        pg.screenshot(path=f"{out}/05-leagues.png")
        pg.get_by_text("English Premier League").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(6)
        print("detail", pg.url); body = pg.inner_text("body"); i = body.find("English Premier League"); print(body[i:i+1500])
        pg.screenshot(path=f"{out}/06-league.png")
        dump("league_dialog", 100)
        body = pg.inner_text("body"); i = body.rfind("English Premier League"); print(body[i-300:i+1500])
    if step == "view":
        login(); pg.goto(BASE + "/leagues", wait_until="networkidle"); time.sleep(3)
        body = pg.inner_text("body"); i = body.find("Total Leagues"); print(body[i:i+500].replace(chr(10)+chr(10), " | "))
        pg.screenshot(path=f"{out}/05-leagues.png")
        pg.locator("xpath=//*[normalize-space(text())='English Premier League']").first.click(); time.sleep(6)
        print("detail", pg.url); body = pg.inner_text("body"); i = body.find("Manage your"); print(body[:2500])
        pg.screenshot(path=f"{out}/06-league.png")
    print("console errors:", errs[:5])
    b.close()
