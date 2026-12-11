"""Zipline functional test via LAN IP.
Usage: zipline_test.py <step> <outdir> [sample-file]
Steps:
  setup   open the site, finish the first-run setup (super admin), screenshots
  use     upload a file through the web UI, upload through the API with the user's token,
          shorten a URL, open the public links, screenshots
  check   after reinstall: sign in, files and the short link still work
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:13300"
step, out = sys.argv[1], sys.argv[2]
USER, PW = "admin", "NasZipline2026!"
os.makedirs(out, exist_ok=True)
STATE = os.path.join(out, "session.json")

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
                        storage_state=STATE if os.path.exists(STATE) and step != "setup" else None)
    pg = ctx.new_page()
    pg.on("console", lambda m: m.type == "error" and print("  console:", m.text[:160]))

    def dump(label):
        print(label, pg.url)
        print("  inputs:", pg.eval_on_selector_all("input", "e => e.map(x => [x.name, x.type, x.placeholder].join('|'))"))
        print("  buttons:", [t.strip() for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:15])

    if step == "setup":
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(2)
        dump("first visit ->")
        pg.fill("input[name=username]", USER)
        pg.fill("input[name=password]", PW)
        pg.fill("input[name=confirmPassword]", PW)
        pg.screenshot(path=f"{out}/01-setup.png")
        pg.get_by_role("button", name="Create account").click()
        pg.wait_for_url(lambda u: "/auth/setup" not in u, timeout=30000); time.sleep(4)
        if "/auth/login" in pg.url:
            pg.fill("input[name=username]", USER); pg.fill("input[name=password]", PW)
            pg.keyboard.press("Enter")
            pg.wait_for_url(lambda u: "/auth/login" not in u, timeout=30000); time.sleep(3)
        dump("after setup ->")
        ctx.storage_state(path=STATE)
        pg.screenshot(path=f"{out}/02-dashboard.png")
        print(pg.locator("body").inner_text()[:400].replace(chr(10), " | "))

    if step == "use":
        sample = sys.argv[3]
        # 1. upload through the web UI
        pg.goto(BASE + "/dashboard/upload/file", wait_until="networkidle"); time.sleep(2)
        if "/auth/login" in pg.url:
            sys.exit("session expired, run setup/login first")
        pg.locator("input[type=file]").set_input_files(sample); time.sleep(2)
        dump("upload page ->")
        pg.screenshot(path=f"{out}/x-upload-before.png")
        btns = pg.get_by_role("button", name="Upload")
        print("upload buttons:", btns.count())
        btns.last.click(); time.sleep(5)
        pg.screenshot(path=f"{out}/03-upload.png")
        print("after upload:", [t for t in pg.locator("body").inner_text().split(chr(10)) if "http" in t][:5])

        # 2. API with the user's token (what ShareX / Flameshot / scripts use)
        tok = ctx.request.get(BASE + "/api/user/token")
        print("token endpoint:", tok.status)
        token = tok.json().get("token")
        r = ctx.request.post(BASE + "/api/upload", headers={"authorization": token},
                             multipart={"file": {"name": "api-note.txt", "mimeType": "text/plain",
                                                 "buffer": b"uploaded through the Zipline API on a NAS\n"}})
        print("api upload:", r.status, r.text()[:300])
        api_url = r.json()["files"][0]["url"]
        r = ctx.request.post(BASE + "/api/user/urls", headers={"authorization": token, "Content-Type": "application/json"},
                             data=json.dumps({"destination": "https://www.terra-master.com/"}))
        print("shorten:", r.status, r.text()[:300])
        short = r.json().get("url")
        json.dump({"api_url": api_url, "short": short}, open(os.path.join(out, "links.json"), "w"))

        # 3. public links from a fresh browser without a session
        anon = b.new_context(viewport={"width": 1440, "height": 900})
        ap = anon.new_page()
        raw = anon.request.get(api_url.replace("/u/", "/raw/") if "/u/" in api_url else api_url)
        print("public file:", raw.status, raw.text()[:60])
        ap.goto(api_url, wait_until="networkidle"); time.sleep(2)
        ap.screenshot(path=f"{out}/05-public-file.png")
        rs = anon.request.get(short, max_redirects=0)
        print("short link:", rs.status, rs.headers.get("location"))
        anon.close()

        pg.goto(BASE + "/dashboard/files", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/04-files.png")
        pg.goto(BASE + "/dashboard/urls", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/06-urls.png")
        ctx.storage_state(path=STATE)

    if step == "check":
        # sign in from scratch: proves the account survived the reinstall
        fresh = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
        fp = fresh.new_page()
        fp.goto(BASE + "/auth/login", wait_until="networkidle"); time.sleep(2)
        print("login page:", fp.url)
        fp.get_by_placeholder("Enter your username").fill(USER, timeout=10000); fp.get_by_placeholder("Enter your password").fill(PW, timeout=10000)
        fp.keyboard.press("Enter")
        fp.wait_for_url(lambda u: "/auth/login" not in u, timeout=30000); time.sleep(3)
        print("signed in ->", fp.url)
        r = fresh.request.get(BASE + "/api/user/files?page=1")
        body = r.json()
        files = body.get("page", body) if isinstance(body, dict) else body
        print("files:", r.status, len(files), [f.get("name") for f in files][:10])
        links = json.load(open(os.path.join(out, "links.json")))
        anon = b.new_context()
        raw = anon.request.get(links["api_url"].replace("/u/", "/raw/"))
        print("public file:", raw.status, raw.text()[:60])
        rs = anon.request.get(links["short"], max_redirects=0)
        print("short link:", rs.status, rs.headers.get("location"))
        anon.close()
        fp.goto(BASE + "/dashboard/files", wait_until="networkidle"); time.sleep(3)
        fp.screenshot(path=f"{out}/07-after-reinstall.png")
        fresh.close()

    b.close()
