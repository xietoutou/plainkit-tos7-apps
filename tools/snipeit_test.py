"""Snipe-IT functional test via LAN IP.
Usage: snipeit_test.py <step> <outdir>
Steps:
  setup   walk the setup wizard (pre-flight, tables, admin user), screenshots
  use     create a personal API token in the UI, create category/model/status/asset/user through the API,
          check the asset out in the UI, upload an asset image, run a backup, screenshots
  check   after reinstall: sign in from scratch, asset, image and backup still there
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18086"
step, out = sys.argv[1], sys.argv[2]
USER, PW = "admin", "NasSnipe2026!x"
os.makedirs(out, exist_ok=True)
STATE = os.path.join(out, "session.json")


def lines(pg, a=0, b=40):
    return [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()][a:b]


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
                        storage_state=STATE if os.path.exists(STATE) and step != "setup" else None)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: print("  pageerror:", str(e)[:160]))

    def login(page):
        page.goto(BASE + "/login", wait_until="networkidle")
        page.fill("input[name=username]", USER); page.fill("input[name=password]", PW)
        page.locator("button[type=submit], input[type=submit]").first.click()
        page.wait_for_load_state("networkidle"); time.sleep(2)
        print("login ->", page.url)

    if step == "setup":
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(1)
        print("first visit ->", pg.url)
        pg.screenshot(path=f"{out}/01-preflight.png", full_page=True)
        pg.get_by_text("Next: Create database tables").click(); pg.wait_for_load_state("networkidle")
        print("tables:", lines(pg, 8, 12))
        pg.get_by_text("Next: Create an Admin User").click(); pg.wait_for_load_state("networkidle")
        pg.fill("input[name=site_name]", "NAS Asset Inventory")
        pg.fill("input[name=first_name]", "NAS"); pg.fill("input[name=last_name]", "Admin")
        pg.fill("input[name=email]", "admin@example.com")
        pg.fill("input[name=username]", USER)
        pg.fill("input[name=password]", PW); pg.fill("input[name=password_confirmation]", PW)
        if pg.locator("input[name=email_creds]").is_checked():
            pg.locator("input[name=email_creds]").uncheck()
        pg.fill("input[name=default_currency]", "USD")
        pg.screenshot(path=f"{out}/02-admin-user.png", full_page=True)
        pg.get_by_text("Next: Save User and Finish").click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        print("after save ->", pg.url, lines(pg, 0, 15))
        if "/setup/done" in pg.url or "/login" in pg.url:
            links = pg.locator("a:visible", has_text="Finished")
            if links.count():
                links.first.click(); pg.wait_for_load_state("networkidle")
        if "/login" in pg.url:
            login(pg)
        pg.screenshot(path=f"{out}/03-dashboard.png")
        print("dashboard ->", pg.url, lines(pg, 0, 12))
        ctx.storage_state(path=STATE)

    if step == "use":
        pg.goto(BASE + "/", wait_until="networkidle")
        if "/login" in pg.url:
            login(pg)
        # 1. personal API token from the UI (exercises the Passport keys)
        pg.goto(BASE + "/account/api", wait_until="networkidle"); time.sleep(2)
        pg.locator("a.btn", has_text="Create New").click(); time.sleep(1)
        pg.fill("#create-token-name", "nas-test")
        pg.locator("#modal-create-token button", has_text="Create New").click(); time.sleep(4)
        token = pg.evaluate("""() => { let best = '';
            for (const el of document.querySelectorAll('textarea, input, code, pre, p, span, div')) {
              const v = (el.value || el.textContent || '').trim();
              if (/^[A-Za-z0-9._-]{200,}$/.test(v) && v.length > best.length) best = v; }
            return best; }""")
        print("token length:", len(token))
        pg.screenshot(path=f"{out}/04-api-token.png")
        H = {"Authorization": "Bearer " + token, "Accept": "application/json", "Content-Type": "application/json"}

        def api(method, path, body=None):
            r = ctx.request.fetch(BASE + "/api/v1" + path, method=method, headers=H,
                                  data=json.dumps(body) if body is not None else None)
            j = r.json() if "json" in (r.headers.get("content-type") or "") else {}
            print(f"  {method} {path}: {r.status} {j.get('status', '')} {str(j.get('messages', ''))[:120]}")
            return j

        cat = api("POST", "/categories", {"name": "Laptops", "category_type": "asset"})["payload"]["id"]
        man = api("POST", "/manufacturers", {"name": "Lenovo"})["payload"]["id"]
        mod = api("POST", "/models", {"name": "ThinkPad T14", "category_id": cat, "manufacturer_id": man,
                                      "model_number": "21HD"})["payload"]["id"]
        labels = api("GET", "/statuslabels").get("rows", [])
        dep = [l["id"] for l in labels if l.get("type") == "deployable"]
        status = dep[0] if dep else api("POST", "/statuslabels", {"name": "Ready to Deploy", "type": "deployable"})["payload"]["id"]
        user = api("POST", "/users", {"first_name": "Jane", "last_name": "Doe", "username": "jdoe",
                                      "password": "JaneDoe2026!x", "password_confirmation": "JaneDoe2026!x"})["payload"]["id"]
        asset = api("POST", "/hardware", {"model_id": mod, "status_id": status, "name": "Office laptop 1", "asset_tag": "NAS-0001",
                                          "serial": "PF3NAS01"})["payload"]
        aid = asset["id"]
        print("asset:", aid, asset.get("asset_tag"))
        api("POST", f"/hardware/{aid}/checkout", {"checkout_to_type": "user", "assigned_user": user,
                                                   "note": "issued from the NAS test"})
        # file attachment on the asset (stored in the data volume)
        r = ctx.request.post(BASE + f"/api/v1/hardware/{aid}/files",
                             headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
                             multipart={"file[]": {"name": "receipt.txt", "mimeType": "text/plain",
                                                   "buffer": b"purchase receipt stored on the NAS\n"}})
        print("  file upload:", r.status, r.text()[:200])
        json.dump({"token": token, "asset": aid, "user": user}, open(os.path.join(out, "ids.json"), "w"))

        pg.goto(BASE + "/hardware", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/05-assets.png")
        pg.goto(BASE + f"/hardware/{aid}", wait_until="networkidle"); time.sleep(3)
        print("asset page:", [l for l in lines(pg, 0, 120) if "Jane" in l or "PF3NAS01" in l or "receipt" in l][:6])
        pg.screenshot(path=f"{out}/06-asset-detail.png")
        # backup from the admin UI (uses mysqldump inside the app image)
        pg.goto(BASE + "/admin/backups", wait_until="networkidle"); time.sleep(2)
        bt = pg.locator("button:visible, a:visible, input[type=submit]:visible", has_text="Generate Backup")
        print("backup buttons:", bt.count())
        if bt.count():
            bt.first.click(); pg.wait_for_load_state("networkidle"); time.sleep(8)
            pg.goto(BASE + "/admin/backups", wait_until="networkidle"); time.sleep(2)
        print("backups:", [l for l in lines(pg, 0, 100) if ".zip" in l][:5])
        pg.screenshot(path=f"{out}/07-backups.png")
        ctx.storage_state(path=STATE)

    if step == "check":
        fresh = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
        fp = fresh.new_page()
        login(fp)
        ids = json.load(open(os.path.join(out, "ids.json")))
        H = {"Authorization": "Bearer " + ids["token"], "Accept": "application/json"}
        a = fresh.request.get(BASE + f"/api/v1/hardware/{ids['asset']}", headers=H)
        j = a.json()
        print("asset via old token:", a.status, j.get("asset_tag"), (j.get("assigned_to") or {}).get("name"))
        f = fresh.request.get(BASE + f"/api/v1/hardware/{ids['asset']}/files", headers=H)
        print("files:", f.status, [r.get("name") for r in f.json().get("rows", [])])
        fp.goto(BASE + "/admin/backups", wait_until="networkidle"); time.sleep(2)
        print("backups:", [l for l in lines(fp, 0, 100) if ".zip" in l][:3])
        fp.goto(BASE + f"/hardware/{ids['asset']}", wait_until="networkidle"); time.sleep(3)
        fp.screenshot(path=f"{out}/08-after-reinstall.png")
        fresh.close()

    b.close()
