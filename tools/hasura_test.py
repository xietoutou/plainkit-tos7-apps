"""Hasura console test via LAN IP. Usage: hasura_test.py <step> <outdir> <secret_file>"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18107"
step, out = sys.argv[1], sys.argv[2]
SECRET = open(sys.argv[3]).read().strip()
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    errs, ext = [], set()
    pg.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:200]))
    pg.on("request", lambda r: ext.add(r.url.split("/")[2]) if r.url.startswith("http") and not r.url.startswith(BASE) else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, textarea:visible").all()[:12]):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        print("  btns", [t.strip()[:30] for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:30])
        pg.screenshot(path=f"{out}/{tag}.png")

    def login():
        pg.goto(BASE + "/console", wait_until="load"); time.sleep(6)
        box = pg.locator("input[type=password], input[name=password], input[placeholder*='secret' i]").first
        box.fill(SECRET)
        cb = pg.locator("input[name=savePassword]")
        if cb.count() and not cb.is_checked():
            pg.get_by_text("Remember on the browser").click(); time.sleep(1)
            print("remember checked:", cb.is_checked())
        pg.locator("button[type=submit], button:has-text('Enter')").first.click()
        time.sleep(6)

    if step == "explore":
        pg.goto(BASE + "/console", wait_until="load"); time.sleep(6)
        dump("login_page")
        pg.locator("input[type=password], input[name=password], input[placeholder*='secret' i]").first.fill("wrong-secret")
        pg.locator("button[type=submit], button:has-text('Enter')").first.click(); time.sleep(4)
        dump("wrong_secret", 600)
        login()
        dump("after_login", 1500)
    elif step in ("browse", "check"):
        login()
        pg.locator("a[href*='/data']").first.click(); time.sleep(5)
        pg.get_by_role("button", name="default").first.click(); time.sleep(4)
        pg.get_by_text("public", exact=True).first.click(); time.sleep(4)
        pg.get_by_text("plants", exact=True).first.click(); time.sleep(5)
        dump(f"browse_{step}", 1500)
        if step == "browse":
            pg.get_by_text("Insert Row", exact=True).first.click(); time.sleep(4)
            dump("insert_form", 800)
            vals = {"name": "Aloe vera", "room": "Bedroom", "water_every_days": "14", "last_watered": "2026-12-01"}
            for col, v in vals.items():
                box = pg.locator(f"input:not([type=radio])[name='{col}']").first
                box.click(); box.fill(v)
            pg.get_by_role("button", name="Insert row").first.click(); time.sleep(4)
            print("after save:", pg.inner_text("body")[-400:])
            pg.get_by_text("Browse", exact=True).first.click(); time.sleep(5)
            dump("browse_after_insert", 1500)
    print("EXTERNAL HOSTS:", sorted(ext))
    print("errors:", errs[:5])
    b.close()
