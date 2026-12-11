"""Odoo functional test via LAN IP.
Usage: odoo_test.py <step> <outdir> <master-password-file> [image.png]
Steps:
  setup   create the database in Odoo's database manager with the generated master password, screenshots
  use     install the Contacts app, create a contact with a photo (filestore), screenshots
  check   after reinstall: sign in from scratch, contact, photo and installed app still there
"""
import base64, os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18092"
step, out, mpw_file = sys.argv[1], sys.argv[2], sys.argv[3]
MASTER = open(mpw_file, encoding="utf-8").read().strip()
DB, EMAIL, PW = "homelab", "admin@example.com", "NasOdoo2026!x"
os.makedirs(out, exist_ok=True)


def rpc(pg, model, method, args, kwargs=None):
    r = pg.request.post(BASE + "/web/dataset/call_kw", data={
        "jsonrpc": "2.0", "method": "call",
        "params": {"model": model, "method": method, "args": args, "kwargs": kwargs or {}}})
    j = r.json()
    if "error" in j:
        raise RuntimeError(str(j["error"])[:400])
    return j["result"]


def login(pg):
    pg.goto(BASE + "/web/login", wait_until="load")
    pg.fill("input[name=login]", EMAIL); pg.fill("input[name=password]", PW)
    pg.locator("button[type=submit]").first.click()
    pg.wait_for_url("**/odoo**", timeout=120000); time.sleep(4)


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()

    if step == "setup":
        pg.goto(BASE + "/", wait_until="load")
        print("first visit ->", pg.url)
        f = pg.locator("form").first
        f.locator("input[name=master_pwd]").fill(MASTER)
        f.locator("input[name=name]").fill(DB)
        f.locator("input[name=login]").fill(EMAIL)
        f.locator("input[name=password]").fill(PW)
        f.locator("select[name=country_code]").select_option(label="Thailand")
        pg.screenshot(path=f"{out}/01-create-database.png")
        t0 = time.time()
        f.locator("input[type=submit], button[type=submit]").first.click()
        pg.wait_for_url("**/odoo**", timeout=600000); time.sleep(5)
        print("database created in %.0fs ->" % (time.time() - t0), pg.url)
        pg.screenshot(path=f"{out}/02-home.png")

    if step == "use":
        login(pg)
        mod = rpc(pg, "ir.module.module", "search_read", [[["name", "=", "contacts"]]], {"fields": ["id", "state"]})
        print("contacts module:", mod)
        if mod and mod[0]["state"] != "installed":
            t0 = time.time()
            rpc(pg, "ir.module.module", "button_immediate_install", [[mod[0]["id"]]])
            print("installed contacts in %.0fs" % (time.time() - t0))
        img = base64.b64encode(open(sys.argv[4], "rb").read()).decode()
        pid = rpc(pg, "res.partner", "create", [{
            "name": "Home Lab Supplies Co.", "is_company": True, "email": "sales@homelab.example",
            "phone": "+66 2 123 4567", "city": "Bangkok", "image_1920": img}])
        print("partner id:", pid)
        rpc(pg, "res.partner", "create", [{"name": "Somchai P.", "parent_id": pid, "function": "Buyer",
                                            "email": "somchai@homelab.example"}])
        pg.goto(BASE + "/odoo/contacts", wait_until="load"); time.sleep(4)
        print("kanban shows partner:", "Home Lab Supplies Co." in pg.locator("body").inner_text())
        pg.screenshot(path=f"{out}/03-contacts.png")
        pg.goto(BASE + f"/odoo/contacts/{pid}", wait_until="load"); time.sleep(4)
        pg.screenshot(path=f"{out}/04-contact-form.png")
        r = pg.request.get(BASE + f"/web/image/res.partner/{pid}/image_1920")
        print("photo:", r.status, r.headers.get("content-type"), len(r.body()))
        pg.goto(BASE + "/odoo/apps", wait_until="load"); time.sleep(4)
        pg.screenshot(path=f"{out}/05-apps.png")
        open(os.path.join(out, "partner_id.txt"), "w").write(str(pid))

    if step == "check":
        login(pg)
        print("login ->", pg.url)
        pid = int(open(os.path.join(out, "partner_id.txt")).read())
        rec = rpc(pg, "res.partner", "read", [[pid]], {"fields": ["name", "child_ids"]})
        print("partner after reinstall:", rec)
        mod = rpc(pg, "ir.module.module", "search_read", [[["name", "=", "contacts"]]], {"fields": ["state"]})
        print("contacts module:", mod)
        r = pg.request.get(BASE + f"/web/image/res.partner/{pid}/image_1920")
        print("photo:", r.status, r.headers.get("content-type"), len(r.body()))
        pg.goto(BASE + f"/odoo/contacts/{pid}", wait_until="load"); time.sleep(4)
        pg.screenshot(path=f"{out}/07-after-reinstall.png")
        r = b.new_context().request.get(BASE + "/web/database/selector")
        print("database list page:", r.status, DB in r.text())

    b.close()
