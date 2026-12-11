"""Libredesk test via LAN IP. Usage: libredesk_test.py <step> <outdir> <password_file> [url_path]"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18108"
step, out = sys.argv[1], sys.argv[2]
PW = open(sys.argv[3]).read().strip()
PATH = sys.argv[4] if len(sys.argv) > 4 else "/"
os.makedirs(out, exist_ok=True)
STATE = os.path.join(out, "state.json")

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
                        storage_state=STATE if step != "login" and os.path.exists(STATE) else None)
    pg = ctx.new_page()
    errs, ext = [], set()
    pg.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:200]))
    pg.on("request", lambda r: ext.add(r.url.split("/")[2]) if r.url.startswith("http") and not r.url.startswith(BASE) else None)
    pg.on("response", lambda r: print("  resp", r.status, r.request.method, r.url[len(BASE):][:90])
          if "/api/" in r.url and r.request.method != "GET" else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, textarea:visible, select:visible").all()[:20]):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"), el.get_attribute("id"))
        print("  btns", [t.strip()[:30] for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:40])
        pg.screenshot(path=f"{out}/{tag}.png")

    if step == "login":
        pg.goto(BASE + "/", wait_until="load"); time.sleep(4)
        dump("login_page", 800)
        pg.locator("input[type=email], input[name=email], input#email").first.fill("System")
        pg.locator("input[type=password]").first.fill(PW)
        pg.locator("button[type=submit]").first.click(); time.sleep(5)
        dump("after_login", 1500)
        ctx.storage_state(path=STATE)
    elif step == "inbox":
        pg.goto(BASE + "/admin/inboxes/new", wait_until="load"); time.sleep(4)
        pg.get_by_text("Live chat", exact=False).first.click(); time.sleep(3)
        pg.locator("main").get_by_text("General", exact=True).last.click(); time.sleep(2)
        dump("inbox_form", 1200)
        pg.locator("input[name='name']").first.fill("Website chat")
        pg.locator("input[name='config.brand_name']").first.fill("Home Lab")
        pg.get_by_role("button", name="Create").first.click(); time.sleep(4)
        dump("inbox_created", 1500)
    elif step == "chat":
        r = pg.request.get(BASE + "/api/v1/inboxes")
        inbox = [i for i in r.json()["data"] if i["name"] == "Website chat"][0]
        print("inbox", inbox.get("id"), inbox.get("uuid"))
        # agent waits on the unassigned list (no reload later: tests the live websocket)
        pg.goto(BASE + "/inboxes/unassigned", wait_until="load"); time.sleep(5)
        wsurls = []
        # visitor on another site with the embed snippet
        vctx = b.new_context(viewport={"width": 1200, "height": 850}, locale="en-US")
        site = "http://172.21.78.227:18999/site.html"
        html = f"""<!doctype html><html><head><title>Home Lab Shop</title></head><body style="font-family:sans-serif">
<h1>Home Lab Shop</h1><p>Questions? Use the chat button.</p>
<script>window.LibredeskSettings = {{ baseURL: '{BASE}', inboxID: '{inbox['uuid']}' }};</script>
<script async src="{BASE}/widget.js"></script></body></html>"""
        open(os.path.join(out, "site.html"), "w", encoding="utf-8").write(html)  # served on :18999 by the test helper
        vp = vctx.new_page()
        vp.on("websocket", lambda w: wsurls.append(w.url))
        vp.on("pageerror", lambda e: errs.append("visitor " + str(e)[:200]))
        vp.on("console", lambda m: print("  v-console", m.type, m.text[:200]))
        vp.on("response", lambda r: print("  v-resp", r.status, r.url[:120]) if ":18999" not in r.url else None)
        vp.goto(site, wait_until="load"); time.sleep(6)
        vp.screenshot(path=f"{out}/visitor_site.png")
        frames = [f for f in vp.frames if f != vp.main_frame]
        print("frames", [f.url[:80] for f in frames])
        # widget.js adds its launcher button to the host page
        vp.locator("body > div button, body button").last.click(); time.sleep(1)
        time.sleep(3)
        frames = [f for f in vp.frames if f != vp.main_frame]
        widget = [f for f in frames if "launcher" not in f.url][0]
        print("widget frame", widget.url[:100])
        print(widget.locator("body").inner_text()[:600])
        widget.get_by_text("Start conversation").first.click(); time.sleep(3)
        print(widget.locator("body").inner_text()[:600])
        for el in widget.locator("input:visible, textarea:visible").all():
            print("  w-in", el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        vp.screenshot(path=f"{out}/visitor_widget.png")
        box = widget.locator("textarea:visible, input[type=text]:visible").last
        box.fill("Hi, does the 4-bay NAS support 2.5 GbE?")
        box.press("Enter"); time.sleep(5)
        print("after send:", widget.locator("body").inner_text()[:600])
        for el in widget.locator("input:visible, textarea:visible").all():
            print("  w-in", el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        vp.screenshot(path=f"{out}/visitor_sent.png")
        # agent page: did the conversation appear without reload?
        time.sleep(4)
        txt = pg.inner_text("body")
        print("AGENT LIVE:", "2.5 GbE" in txt or "4-bay" in txt)
        dump("agent_live", 1500)
        pg.get_by_text("Hi, does the 4-bay NAS support 2.5 GbE?").first.click(); time.sleep(4)
        ed = pg.locator("[contenteditable=true]").last
        ed.click(); pg.keyboard.type("Yes, both 2.5 GbE ports work with link aggregation. Anything else?")
        time.sleep(1)
        sendb = pg.get_by_role("button", name="Send")
        if sendb.count():
            sendb.first.click()
        else:
            pg.keyboard.press("Control+Enter")
        time.sleep(5)
        dump("agent_replied", 1200)
        vtxt = widget.locator("body").inner_text()
        print("VISITOR GOT REPLY:", "link aggregation" in vtxt)
        vp.screenshot(path=f"{out}/visitor_reply.png")
        vctx.storage_state(path=os.path.join(out, "visitor_state.json"))
        open(os.path.join(out, "inbox_uuid.txt"), "w").write(inbox["uuid"])
        print("visitor ws:", wsurls)
        vctx.close()
    elif step == "agent":
        pg.goto(BASE + "/admin/teams/agents/new", wait_until="load"); time.sleep(4)
        pg.locator("input[name=first_name]").fill("Mali")
        pg.locator("input[name=last_name]").fill("Support")
        pg.locator("input[name=email]").fill("mali@homelab.example")
        pg.locator("input[placeholder='Select roles']").click(); time.sleep(1)
        pg.get_by_role("option", name="Agent").first.click(); time.sleep(1)
        pg.keyboard.press("Escape")
        cb = pg.locator("button[role=checkbox], input[type=checkbox]").last
        print("welcome email checkbox state:", cb.get_attribute("data-state") or cb.get_attribute("aria-checked"))
        if (cb.get_attribute("data-state") or "") == "checked":
            cb.click()
        pg.get_by_role("button", name="Create").first.click(); time.sleep(4)
        dump("agent_created", 900)
        agents = pg.request.get(BASE + "/api/v1/agents").json()["data"]
        aid = [a for a in agents if a.get("email") == "mali@homelab.example"][0]["id"]
        pg.goto(f"{BASE}/admin/teams/agents/{aid}/edit", wait_until="load"); time.sleep(4)
        dump("agent_edit", 300)
        pg.locator("input[name=new_password]").fill("Mali-Support-2026")
        pg.get_by_role("button", name="Save").first.click(); time.sleep(4)
        actx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
        ap = actx.new_page()
        ap.goto(BASE + "/", wait_until="load"); time.sleep(3)
        ap.locator("input#email").fill("mali@homelab.example")
        ap.locator("input[type=password]").fill("Mali-Support-2026")
        ap.locator("button[type=submit]").first.click(); time.sleep(5)
        t = ap.inner_text("body")
        print("AGENT LOGIN OK:", "Sign in to your account" not in t, "| sees admin menu:", "Admin" in t)
        r = ap.request.get(BASE + "/api/v1/inboxes")
        print("agent GET /api/v1/inboxes (admin API):", r.status)
        ap.screenshot(path=f"{out}/agent_mali.png")
        actx.close()
    elif step == "look":
        pg.goto(BASE + PATH, wait_until="load"); time.sleep(5)
        dump("look_" + PATH.strip("/").replace("/", "_")[:40], 2500)
    print("EXTERNAL HOSTS:", sorted(ext))
    print("errors:", errs[:5])
    b.close()
