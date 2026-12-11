"""OliveTin functional test via LAN IP.
Usage: olivetin_test.py <step> <outdir>
Steps:
  probe   list what the start page shows
  use     run the packaged actions from the web UI (with arguments), screenshots
  check   after reinstall: actions and the edited config are still there, logs page
"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:11337"
step, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)


def open_home(pg):
    pg.goto(BASE + "/", wait_until="load"); time.sleep(5)


def body(pg):
    return pg.locator("body").inner_text()


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()

    if step == "probe":
        open_home(pg)
        pg.screenshot(path=f"{out}/x-home.png")
        print([l for l in body(pg).split("\n") if l.strip()][:40])
        print(pg.eval_on_selector_all("button,a,input", "e=>e.filter(x=>x.offsetParent!==null).map(x=>x.tagName+'|'+(x.innerText||x.value||x.getAttribute('href')||'').trim().slice(0,40))")[:40])

    if step == "use":
        open_home(pg)
        pg.screenshot(path=f"{out}/01-actions.png")

        def run(title, args=None, shot=None, wait=8):
            open_home(pg)
            pg.get_by_role("button", name=title).click(); time.sleep(2)
            for k, v in (args or {}).items():
                pg.locator(f"input[name={k}]").fill(v)
            if pg.locator("button[name=start]:visible").count():
                if shot == "02-arguments.png":
                    pg.screenshot(path=f"{out}/{shot}")
                pg.locator("button[name=start]").click()
            time.sleep(wait)
            t = body(pg)
            if shot and shot != "02-arguments.png":
                pg.screenshot(path=f"{out}/{shot}")
            return t

        t = run("Ping a host", {"host": "1.1.1.1", "count": "2"}, "02-arguments.png", 8)
        pg.screenshot(path=f"{out}/03-ping-output.png")
        print("ping ok:", "2 packets transmitted" in t, [l for l in t.splitlines() if "transmitted" in l or "Exit" in l.title()][:3])
        t = run("Check a website", {"url": "https://example.com"}, "04-website.png", 8)
        print("website:", [l for l in t.splitlines() if l.startswith("HTTP")][:2])
        t = run("Look up DNS", {"host": "example.com"}, None, 6)
        print("dns lines:", len([l for l in t.splitlines() if "STREAM" in l]))
        t = run("Free space of the app folder", None, None, 5)
        print("df:", [l for l in t.splitlines() if "/config" in l][:1])
        pg.goto(BASE + "/logs", wait_until="load"); time.sleep(4)
        t = body(pg)
        print("logs page lists:", [a for a in ("Ping a host", "Check a website", "Look up DNS", "Free space") if a in t])
        pg.screenshot(path=f"{out}/05-logs.png")

    if step == "check":
        open_home(pg)
        t = body(pg)
        print("actions after reinstall:", [a for a in ("Ping a host", "Check a website", "Say hello from my config") if a in t])
        t2 = None
        pg.get_by_role("button", name="Say hello from my config").click(); time.sleep(5)
        t2 = body(pg)
        print("custom action output:", "hello from the edited config" in t2)
        pg.screenshot(path=f"{out}/06-custom-action.png")
        pg.goto(BASE + "/logs", wait_until="load"); time.sleep(4)
        pg.screenshot(path=f"{out}/07-after-reinstall.png")

    b.close()
