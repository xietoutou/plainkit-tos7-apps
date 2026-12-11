"""Halo functional test via LAN IP.
Usage: halo_test.py <step> <outdir>
Steps:
  setup   finish the setup wizard (site title, admin account), sign in to the console
  post    sign in, create and publish a post and upload an attachment through the console API, screenshots
  check   after reinstall: sign in, the post and the attachment are still there
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18090"
step, out = sys.argv[1], sys.argv[2]
USER, PW = "admin", "NasHalo2026Test!"
os.makedirs(out, exist_ok=True)
CAPI = BASE + "/apis/api.console.halo.run/v1alpha1"

with sync_playwright() as p:
    b = p.chromium.launch()
    STATE = os.path.join(out, "session.json")  # reuse the session: Halo rate-limits repeated sign-ins
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
                        storage_state=STATE if os.path.exists(STATE) and step != "setup" else None)
    pg = ctx.new_page()

    def login():
        pg.goto(BASE + "/console", wait_until="networkidle"); time.sleep(2)
        if "/login" not in pg.url:
            print("session reused ->", pg.url); return
        pg.goto(BASE + "/login", wait_until="networkidle"); time.sleep(2)
        pg.locator("input:visible").nth(0).fill(USER)
        pg.locator("input[type=password]:visible").first.fill(PW)
        pg.keyboard.press("Enter")
        pg.wait_for_url(lambda u: "/login" not in u, timeout=30000); time.sleep(2)
        print("logged in ->", pg.url)
        ctx.storage_state(path=STATE)

    def api(method, url, **kw):
        xsrf = next((c["value"] for c in ctx.cookies() if c["name"] == "XSRF-TOKEN"), "")
        h = kw.pop("headers", {}); h["X-XSRF-TOKEN"] = xsrf
        r = ctx.request.fetch(url, method=method, headers=h, **kw)
        print(" ", method, url.replace(BASE, ""), r.status)
        assert r.status < 300, r.text()[:400]
        return r.json() if r.body() else None

    if step == "setup":
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(2)
        print("url:", pg.url)
        for i, el in enumerate(pg.locator("input:visible, select:visible").all()):
            print(i, el.evaluate("e => [e.tagName, e.name, e.type, e.value, e.placeholder]"))
        pg.fill("input[name=siteTitle]", "My NAS Blog")
        pg.fill("input[name=username]", USER)
        pg.fill("input[name=email]", "admin@example.com")
        pw = pg.locator("input[type=password]:visible")
        pw.nth(0).fill(PW); pw.nth(1).fill(PW)
        pg.screenshot(path=f"{out}/01-setup.png")
        def show(r):
            if r.request.method != "GET":
                print("  resp", r.request.method, r.url.replace(BASE, ""), r.status)
                print("  req body:", (r.request.post_data or "")[:300].replace(PW, "***"))
                try: print("  resp body:", r.text()[:500])
                except Exception as e: print("  (no body)", e)
        pg.on("response", show)
        pg.on("console", lambda m: m.type == "error" and print("  console:", m.text[:200]))
        pg.get_by_role("button", name="Setup", exact=True).click()
        time.sleep(4); pg.screenshot(path=f"{out}/x-after-setup.png")
        print("PAGE:", pg.locator("body").inner_text()[:600].replace(chr(10), " | "))
        pg.wait_for_url(lambda u: "/system/setup" not in u, timeout=30000, wait_until="commit"); time.sleep(5)
        print("after setup ->", pg.url)
        if "/login" in pg.url:
            login()
        pg.screenshot(path=f"{out}/02-console.png")
        print(pg.locator("body").inner_text()[:300].replace(chr(10), " | "))

    if step == "post":
        login()
        html = "<p>This post was written on a TerraMaster NAS. Halo runs in Docker with PostgreSQL.</p>"
        body = {
            "post": {"apiVersion": "content.halo.run/v1alpha1", "kind": "Post",
                     "metadata": {"name": "hello-from-the-nas", "annotations": {}},
                     "spec": {"title": "Hello from the NAS", "slug": "hello-from-the-nas", "template": "", "cover": "",
                              "deleted": False, "publish": False, "pinned": False, "allowComment": True,
                              "visible": "PUBLIC", "priority": 0, "excerpt": {"autoGenerate": True, "raw": ""},
                              "categories": [], "tags": [], "htmlMetas": []}},
            "content": {"raw": html, "content": html, "rawType": "HTML"},
        }
        names = [i["post"]["metadata"]["name"] for i in api("GET", CAPI + "/posts")["items"]]
        if "hello-from-the-nas" not in names:
            api("POST", CAPI + "/posts", data=json.dumps(body), headers={"Content-Type": "application/json"})
            api("PUT", CAPI + "/posts/hello-from-the-nas/publish")
        img = open(os.path.join(out, "01-setup.png"), "rb").read()
        att = api("POST", CAPI + "/attachments/upload",
                  multipart={"file": {"name": "nas-photo.png", "mimeType": "image/png", "buffer": img},
                             "policyName": "default-policy"})
        print("attachment:", att["metadata"]["name"], att.get("status", {}).get("permalink"))
        time.sleep(3)
        pg.goto(BASE + "/console/posts", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/03-posts.png")
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/04-site.png")
        print("home shows post:", "Hello from the NAS" in pg.locator("body").inner_text())
        pg.goto(BASE + "/archives/hello-from-the-nas", wait_until="networkidle"); time.sleep(2)
        print("post page:", pg.title(), "|", "written on a TerraMaster NAS" in pg.locator("body").inner_text())
        pg.screenshot(path=f"{out}/05-post.png")
        link = att.get("status", {}).get("permalink")
        if link:
            r = ctx.request.get(BASE + link if link.startswith("/") else link)
            print("attachment download:", r.status, r.headers.get("content-type"), len(r.body()), "bytes, same as upload:", r.body() == img)

    if step == "backup":
        login()
        MAPI = BASE + "/apis/migration.halo.run/v1alpha1/backups"
        bk = api("POST", MAPI, data=json.dumps({"apiVersion": "migration.halo.run/v1alpha1", "kind": "Backup",
                                                 "metadata": {"generateName": "backup-"}, "spec": {}}),
                 headers={"Content-Type": "application/json"})
        name = bk["metadata"]["name"]
        for _ in range(40):
            st = api("GET", MAPI + "/" + name).get("status", {})
            if st.get("phase") in ("SUCCEEDED", "FAILED"):
                break
            time.sleep(3)
        print("backup:", name, st.get("phase"), st.get("filename"), st.get("size"), st.get("failureMessage", ""))
        pg.goto(BASE + "/console/backup", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/06-backup.png")

    if step == "check":
        login()
        posts = api("GET", CAPI + "/posts")
        print("posts:", [(i["post"]["spec"]["title"], i["post"]["spec"].get("publish")) for i in posts["items"]])
        atts = api("GET", CAPI + "/attachments")
        print("attachments:", [i["spec"]["displayName"] for i in atts["items"]])
        pg.goto(BASE + "/archives/hello-from-the-nas", wait_until="networkidle"); time.sleep(2)
        print("post page still served:", "written on a TerraMaster NAS" in pg.locator("body").inner_text())

    b.close()
