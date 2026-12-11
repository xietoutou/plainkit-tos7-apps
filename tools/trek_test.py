"""TREK functional test via LAN IP. Usage: trek_test.py <step> <outdir> [initial_password_file]
steps: first (login with generated password, forced change), trip (create trip + place + note), check (data still there)
"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18104"
EMAIL, NEWPW = "admin@trek.local", "Plainkit-Trek-2026!"
step, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if os.environ.get("TREK_GL") else [])
    STATE = os.path.join(out, "state.json")
    use_state = step not in ("first",) and os.path.exists(STATE)
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
                        storage_state=STATE if use_state else None)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:200]))
    pg.on("response", lambda r: print("  resp", r.status, r.request.method, r.url[len(BASE):][:90])
          if "/api/" in r.url and r.request.method != "GET" else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, select:visible, textarea:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        print("  btns", [t.strip()[:30] for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:40])
        pg.screenshot(path=f"{out}/{tag}.png")

    def login(pw):
        if use_state:
            pg.goto(BASE + "/dashboard", wait_until="load"); time.sleep(4)
            if "/login" not in pg.url:
                close_overlay(); return
        pg.goto(BASE + "/login", wait_until="load"); time.sleep(3)
        for a in range(6):
            try:
                pg.locator("input[type=email]").last.fill(EMAIL, timeout=5000, force=True)
                pg.locator("input[type=password]").last.fill(pw, timeout=5000, force=True)
                break
            except Exception:
                if a == 5:
                    dump("login_not_visible", 800); raise
                pg.reload(wait_until="load"); time.sleep(3)
        pg.get_by_role("button", name="Sign In").last.click()
        time.sleep(5)
        ctx.storage_state(path=STATE)
        close_overlay()

    def close_overlay():
        for _ in range(3):
            try:
                pg.wait_for_selector(".rn-overlay", timeout=8000)
            except Exception:
                return
            time.sleep(1.5)
            btns = pg.eval_on_selector_all(".rn-overlay button", "e=>e.map(x=>[x.className,x.getAttribute('aria-label'),x.title,x.innerText.slice(0,20)].join('|'))")
            print("  overlay buttons", btns)
            cl = pg.locator(".rn-overlay button[aria-label*=lose], .rn-overlay button[title*=lose], .rn-overlay button[class*=close]")
            if cl.count():
                cl.first.click()
            else:
                pg.mouse.click(1364, 75)
            time.sleep(2)

    if step == "first":
        login(open(sys.argv[3]).read().strip())
        dump("after_first_login", 600)
        pw = pg.locator("input[type=password]:visible")
        pw.nth(0).fill(NEWPW); pw.nth(1).fill(NEWPW)
        pg.get_by_role("button", name="Update password").click()
        time.sleep(5)
        dump("after_change", 2000)
    elif step == "newtrip":
        login(NEWPW)
        pg.get_by_role("button", name="New Trip").last.click(); time.sleep(2)
        pg.fill("input[placeholder='e.g. Summer in Japan']", "Bangkok Weekend")
        pg.fill("textarea[placeholder='What is this trip about?']", "PlainKit packaging test trip")
        pg.get_by_role("button", name="Create New Trip").click(); time.sleep(5)
        close_overlay()
        dump("trip_page", 2500)
    elif step == "place":
        login(NEWPW)
        trips = pg.evaluate("fetch('/api/trips',{credentials:'include'}).then(r=>r.json())")
        print("trips", str(trips)[:300])
        tl = trips.get("trips", trips) if isinstance(trips, dict) else trips
        tid = tl[0]["id"]
        pg.goto(f"{BASE}/trips/{tid}", wait_until="load"); time.sleep(6)
        close_overlay()
        dump("trip_planner", 300)
        pg.get_by_role("button", name="Add Place/Activity").first.click(); time.sleep(2)
        dump("place_dialog", 1500)
    elif step == "data":
        login(NEWPW)
        res = pg.evaluate("""async () => {
          const j = async (m, u, b) => { const r = await fetch(u, {method: m, credentials: 'include',
              headers: b ? {'Content-Type': 'application/json'} : {}, body: b ? JSON.stringify(b) : undefined});
              return [r.status, await r.json().catch(() => null)]; };
          const out = {};
          const trips = (await j('GET', '/api/trips'))[1].trips; const tid = trips[0].id; out.tid = tid;
          out.place = await j('POST', `/api/trips/${tid}/places`, {name: 'Wat Arun', lat: 13.7437, lng: 100.4889,
              address: '158 Thanon Wang Doem, Bangkok', notes: 'Temple of Dawn, go at sunset'});
          const pid = out.place[1].place.id;
          const days = (await j('GET', `/api/trips/${tid}/days`))[1]; out.days = Object.keys(days);
          const dl = days.days || days; const did = dl[0].id;
          out.assign = await j('POST', `/api/trips/${tid}/days/${did}/assignments`, {place_id: pid});
          const fd = new FormData();
          fd.append('file', new Blob(['%PDF-1.4\\n% plainkit test booking\\n'], {type: 'application/pdf'}), 'hotel-booking.pdf');
          const r = await fetch(`/api/trips/${tid}/files`, {method: 'POST', credentials: 'include', body: fd});
          out.file = [r.status, await r.json().catch(() => null)];
          return out; }""")
        for k, v in res.items():
            print(k, str(v)[:300])
    elif step == "check":
        login(NEWPW)
        res = pg.evaluate("""async () => {
          const g = async u => (await fetch(u, {credentials: 'include'})).json();
          const trips = (await g('/api/trips')).trips; const tid = trips[0].id;
          const places = (await g(`/api/trips/${tid}/places`)).places;
          const files = await g(`/api/trips/${tid}/files`);
          return {trips: trips.map(t => t.title), places: places.map(p => p.name), files: JSON.stringify(files).slice(0, 300)}; }""")
        print("CHECK", res)
        ok = res["trips"] == ["Bangkok Weekend"] and "Wat Arun" in res["places"] and "hotel-booking.pdf" in res["files"]
        print("CHECK_OK" if ok else "CHECK_FAIL")
        pg.goto(BASE + "/trips/1", wait_until="load"); time.sleep(8)
        pg.screenshot(path=f"{out}/check_trip.png")
    elif step == "shots":
        login(NEWPW)
        pg.goto(BASE + "/dashboard", wait_until="load"); time.sleep(6); close_overlay()
        pg.screenshot(path=f"{out}/shot_dashboard.png")
        pg.goto(BASE + "/trips/1", wait_until="load"); time.sleep(10); close_overlay()
        pg.screenshot(path=f"{out}/shot_trip.png")
        print("SHOTS_OK")
    elif step == "dump":
        login(NEWPW)
        if len(sys.argv) > 3:
            pg.goto(BASE + sys.argv[3], wait_until="load"); time.sleep(4)
        dump("dump", 3000)
    print("errors:", errs[:5])
    b.close()
