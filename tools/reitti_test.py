"""Functional test for the Reitti package.

usage: reitti_test.py <base_url> <outdir> <gpx_file> <step>
steps: setup - set the admin password on the setup page, log in, import a GPX day, check the
               processed timeline and the map tiles, send a point through the OwnTracks API
       check - after reinstall: log in, the timeline of the imported day is still there
"""
import re, sys, time, datetime as dt
from playwright.sync_api import sync_playwright

BASE, OUT, GPX, STEP = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/") + "/", sys.argv[3], sys.argv[4]
PW = "Plainkit-Reitti-2026!"
DAY = BASE + "/?startDate=2026-12-01&endDate=2026-12-01"


def login(page):
    page.goto(BASE + "/login", wait_until="load"); time.sleep(2)
    page.fill("#username", "admin")
    page.fill("#password", PW)
    page.keyboard.press("Enter"); time.sleep(5)
    assert page.locator("#password").count() == 0, "login failed"


def timeline(page, shot):
    tiles = []
    page.on("response", lambda r: tiles.append(r.status) if "/api/v1/tiles/" in r.url else None)
    page.goto(DAY, wait_until="load"); time.sleep(15)
    body = page.inner_text("body")
    j = body.find("Finished processing")
    print(body[j:j + 400].replace("\n", " | "))
    page.screenshot(path=OUT + shot)
    trips, stays = body.count("Trip"), body.count("Duration:")
    print("trips:", trips, "stays:", stays, "tile responses 200/other:", tiles.count(200), len(tiles) - tiles.count(200))
    return trips, stays, tiles


with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    page = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US", timezone_id="Asia/Bangkok").new_page()
    if STEP == "setup":
        page.goto(BASE + "/", wait_until="load"); time.sleep(3)
        print("first page:", page.url)
        assert "/setup" in page.url
        page.fill("#password", PW)
        page.fill("#displayName", "Admin")
        page.screenshot(path=OUT + "01-setup.png")
        page.get_by_text("Complete Setup").click(); time.sleep(4)
        login(page)

        page.goto(BASE + "/settings/import", wait_until="load"); time.sleep(3)
        page.locator("input[type=file][accept='.gpx']").set_input_files(GPX)
        page.get_by_role("button", name="Upload GPX File").click(); time.sleep(6)
        body = page.inner_text("body")
        m = re.search(r"Successfully processed \d+ file\(s\) with \d+ location points", body)
        print("import:", m.group(0) if m else None)
        page.screenshot(path=OUT + "02-import.png")
        assert m
        for _ in range(24):
            page.goto(BASE + "/settings/job-status", wait_until="load"); time.sleep(3)
            if "Everything is up to date" in page.inner_text("body") and "COMPLETED" in page.inner_text("body"):
                break
            time.sleep(5)
        trips, stays, tiles = timeline(page, "03-timeline.png")
        assert trips >= 4 and stays >= 5 and tiles.count(200) > 0

        page.goto(BASE + "/settings/api-tokens", wait_until="load"); time.sleep(3)
        token = re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", page.inner_text("body")).group(0)
        tst = int(dt.datetime(2026, 12, 2, 2, 0, tzinfo=dt.timezone.utc).timestamp())
        r = page.request.post(BASE + "/api/v1/ingest/owntracks", headers={"X-API-Token": token},
                              data={"_type": "location", "acc": 10, "lat": 13.7563, "lon": 100.5018, "tst": tst})
        print("owntracks ingest:", r.status, r.text()[:120])
        bad = page.request.post(BASE + "/api/v1/ingest/owntracks", headers={"X-API-Token": "00000000-0000-0000-0000-000000000000"},
                                data={"_type": "location", "acc": 10, "lat": 13.7563, "lon": 100.5018, "tst": tst + 60})
        print("owntracks with a wrong token:", bad.status)
        assert r.status == 200 and bad.status in (401, 403)
        page.goto(BASE + "/settings/api-tokens", wait_until="load"); time.sleep(3)
        used = "owntracks" in page.inner_text("body").lower()
        print("token usage listed:", used)
        page.screenshot(path=OUT + "04-api-token.png")
        assert used
    elif STEP == "check":
        page.goto(BASE + "/", wait_until="load"); time.sleep(3)
        print("first page:", page.url)
        assert "/setup" not in page.url
        login(page)
        trips, stays, tiles = timeline(page, "05-after-reinstall.png")
        assert trips >= 4 and stays >= 5
    b.close()
print("OK", STEP)
