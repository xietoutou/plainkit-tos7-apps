"""NetBox functional test via LAN IP.
Usage: netbox_test.py <step> <outdir> <admin-password-file>
Steps:
  use     sign in with the generated password, create an API token in the UI, build a small inventory through
          the REST API (site, device, prefix, next free IP), attach an image to the site in the UI, upload and
          run a custom script (runs on the background worker), screenshots
  check   after reinstall: sign in from scratch, objects, image and script results still there
"""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18087"
step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
PW = open(pwfile).read().strip()
os.makedirs(out, exist_ok=True)
SCRIPT = b'''from extras.scripts import Script
from dcim.models import Device, Site


class InventoryCount(Script):
    class Meta:
        name = "Inventory count"
        description = "Counts sites and devices"

    def run(self, data, commit):
        msg = f"{Site.objects.count()} site(s), {Device.objects.count()} device(s)"
        self.log_success(msg)
        return msg
'''


def lines(pg, a=0, b=60):
    return [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()][a:b]


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    rq = p.request.new_context()  # API calls without the browser session (token auth only)

    def login(page, shot=None):
        page.goto(BASE + "/login/", wait_until="networkidle")
        page.fill("#id_username", "admin"); page.fill("#id_password", PW)
        if shot:
            page.screenshot(path=shot)
        page.get_by_role("button", name="Sign In").click(); page.wait_for_load_state("networkidle")
        print("login ->", page.url)

    if step == "use":
        login(pg, f"{out}/01-login.png")
        pg.screenshot(path=f"{out}/02-home.png")
        # 1. API token (v2 tokens use the generated pepper)
        pg.goto(BASE + "/user/api-tokens/add/", wait_until="networkidle")
        pg.fill("#id_description", "nas-test")
        pg.locator("button[type=submit]", has_text="Create").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
        m = re.search(r"nbt_[A-Za-z0-9]+\.[A-Za-z0-9]+", pg.locator("body").inner_text())
        token = m.group(0) if m else ""
        print("token:", bool(token), pg.url)
        H = {"Authorization": "Bearer " + token, "Accept": "application/json", "Content-Type": "application/json"}

        def api(method, path, body=None):
            r = rq.fetch(BASE + "/api" + path, method=method, headers=H,
                                  data=json.dumps(body) if body is not None else None)
            try:
                j = r.json()
            except Exception:
                j = {}
            print(f"  {method} {path}: {r.status} {str(j)[:150] if r.status >= 300 else ''}")
            return j

        site = api("POST", "/dcim/sites/", {"name": "Home Lab", "slug": "home-lab", "status": "active"})
        man = api("POST", "/dcim/manufacturers/", {"name": "TerraMaster", "slug": "terramaster"})
        dt = api("POST", "/dcim/device-types/", {"manufacturer": man["id"], "model": "F4-424", "slug": "f4-424"})
        role = api("POST", "/dcim/device-roles/", {"name": "Storage", "slug": "storage", "color": "2196f3"})
        dev = api("POST", "/dcim/devices/", {"name": "nas-01", "device_type": dt["id"], "role": role["id"],
                                              "site": site["id"], "status": "active"})
        pfx = api("POST", "/ipam/prefixes/", {"prefix": "10.10.0.0/24", "status": "active", "description": "Home LAN"})
        ip = api("POST", f"/ipam/prefixes/{pfx['id']}/available-ips/", {"description": "nas-01 management"})
        if isinstance(ip, list):
            ip = ip[0]
        print("next free IP:", ip.get("address"))
        # 2. image attachment on the site (media volume)
        pg.goto(BASE + f"/dcim/sites/{site['id']}/", wait_until="networkidle")
        pg.locator("a", has_text="Attach an image").first.click(); pg.wait_for_load_state("networkidle")
        print("image form:", pg.url, pg.eval_on_selector_all("input", "e=>e.filter(x=>x.type!=='hidden').map(x=>x.name+'|'+x.type)"))
        pg.locator("input[type=file]").first.set_input_files(sys.argv[4])
        if pg.locator("#id_name").count():
            pg.fill("#id_name", "rack photo")
        pg.locator("button[type=submit]", has_text="Create").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
        print("after image ->", pg.url)
        # 3. custom script, run by the background worker
        pg.goto(BASE + "/extras/scripts/add/", wait_until="networkidle")
        pg.locator("#id_upload_file").set_input_files(files=[{"name": "inventory.py", "mimeType": "text/x-python", "buffer": SCRIPT}])
        pg.locator("button[type=submit]", has_text="Create").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
        print("after script upload ->", pg.url)
        scripts = api("GET", "/extras/scripts/").get("results", [])
        sid = [s["id"] for s in scripts if s.get("name") in ("Inventory count", "InventoryCount")]
        print("scripts:", [s.get("name") for s in scripts])
        job = api("POST", f"/extras/scripts/{sid[0]}/", {"data": {}, "commit": True})
        jid = (job.get("result") or {}).get("id") or job.get("id")
        status = None
        for _ in range(30):
            j = api("GET", f"/core/jobs/{jid}/") if jid else {}
            status = (j.get("status") or {}).get("value")
            if status in ("completed", "errored", "failed"):
                break
            time.sleep(2)
        print("script job:", jid, status, str(j.get("data"))[:200])
        json.dump({"token": token, "site": site["id"], "device": dev["id"], "ip": ip.get("address"), "job": jid},
                  open(os.path.join(out, "ids.json"), "w"))
        pg.goto(BASE + f"/dcim/sites/{site['id']}/", wait_until="networkidle"); time.sleep(2)
        pg.screenshot(path=f"{out}/03-site.png", full_page=True)
        pg.goto(BASE + f"/dcim/devices/{dev['id']}/", wait_until="networkidle"); time.sleep(1)
        pg.screenshot(path=f"{out}/04-device.png")
        pg.goto(BASE + f"/ipam/prefixes/{pfx['id']}/ip-addresses/", wait_until="networkidle"); time.sleep(1)
        pg.screenshot(path=f"{out}/05-prefix-ips.png")
        pg.goto(BASE + f"/core/jobs/{jid}/", wait_until="networkidle"); time.sleep(1)
        pg.screenshot(path=f"{out}/06-script-job.png", full_page=True)

    if step == "check":
        login(pg)
        ids = json.load(open(os.path.join(out, "ids.json")))
        H = {"Authorization": "Bearer " + ids["token"], "Accept": "application/json"}
        for path in [f"/dcim/sites/{ids['site']}/", f"/dcim/devices/{ids['device']}/", f"/core/jobs/{ids['job']}/",
                     f"/extras/image-attachments/?object_type=dcim.site&object_id={ids['site']}"]:
            r = rq.get(BASE + "/api" + path, headers=H)
            j = r.json()
            print(path, r.status, j.get("name") or (j.get("status") or {}).get("value") or j.get("count"))
        imgs = rq.get(BASE + f"/api/extras/image-attachments/?object_type=dcim.site&object_id={ids['site']}", headers=H).json()
        for im in imgs.get("results", []):
            r = ctx.request.get(im["image"])  # media needs a signed-in session
            print("image file:", r.status, len(r.body()))
        pg.goto(BASE + f"/dcim/sites/{ids['site']}/", wait_until="networkidle"); time.sleep(2)
        pg.screenshot(path=f"{out}/07-after-reinstall.png", full_page=True)

    b.close()
