"""Test helper for the plainkit-ralph package (REST API and Chromium through Playwright).

RALPH_BASE=http://<lan-ip>:18213 python ralph_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  token USER PW                       print the HTTP status of /api-token-auth/ (200 = right password)
  call USER PW METHOD PATH [JSON]     one API call as USER
  seed USER PW                        create made-up manufacturers, models, a warehouse, back office assets,
                                      a data center with a server room, a rack and servers
  login USER PW                       sign in through the web page, print the page text
  shot USER PW PATH OUT.png           sign in (USER "-" = no sign-in), open PATH, save a screenshot
  attach USER PW PATH FILE            sign in, open PATH (an object's attachment tab) and upload FILE
  hosts USER PW PATH...               sign in, open the pages and list every host the browser contacted
  crawl USER PW                       sign in, collect the links of the menus and list pages, then request each
                                      link without a session and list the ones that do not ask for a sign-in
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("RALPH_BASE", "http://127.0.0.1:18213").rstrip("/")


def req(method, path, data=None, token=None, form=False):
    h = {}
    if token:
        h["Authorization"] = "Token " + token
    body = None
    if data is not None:
        if form:
            body = urllib.parse.urlencode(data).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            body = json.dumps(data).encode()
            h["Content-Type"] = "application/json"
    r = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw[:300]


def token(user, pw):
    st, d = req("POST", "/api-token-auth/", {"username": user, "password": pw}, form=True)
    if st != 200:
        raise SystemExit(f"token {user}: {st} {d}")
    return d["token"]


def find_or_create(t, ep, key, data):
    st, d = req("GET", f"/api/{ep}/?{urllib.parse.urlencode({key: data[key]})}", token=t)
    if st == 200 and d.get("count"):
        return d["results"][0]["id"]
    st, d = req("POST", f"/api/{ep}/", data, t)
    if st not in (200, 201):
        raise SystemExit(f"create {ep} {data}: {st} {d}")
    return d["id"]


def seed(t):
    dell = find_or_create(t, "manufacturers", "name", {"name": "Dell"})
    lenovo = find_or_create(t, "manufacturers", "name", {"name": "Lenovo"})
    apc = find_or_create(t, "manufacturers", "name", {"name": "APC"})
    st, d = req("GET", "/api/regions/", token=t)
    region = d["results"][0]["id"] if d.get("count") else find_or_create(t, "regions", "name", {"name": "Head office"})
    print("region", region, [r["name"] for r in d.get("results", [])])
    lap = find_or_create(t, "categories", "name", {"name": "Laptops", "code": "LT", "imei_required": False})
    mon = find_or_create(t, "categories", "name", {"name": "Monitors", "code": "MO"})
    srv = find_or_create(t, "categories", "name", {"name": "Servers", "code": "SR"})
    ups = find_or_create(t, "categories", "name", {"name": "UPS", "code": "UP"})
    m_lat = find_or_create(t, "assetmodels", "name", {"name": "Latitude 7450", "manufacturer": dell, "category": lap, "type": 2})
    m_tp = find_or_create(t, "assetmodels", "name", {"name": "ThinkPad T14 Gen 5", "manufacturer": lenovo, "category": lap, "type": 2})
    m_mon = find_or_create(t, "assetmodels", "name", {"name": "UltraSharp U2724D", "manufacturer": dell, "category": mon, "type": 2})
    m_r760 = find_or_create(t, "assetmodels", "name", {"name": "PowerEdge R760", "manufacturer": dell, "category": srv,
                                                         "type": 1, "height_of_device": 2})
    m_ups = find_or_create(t, "assetmodels", "name", {"name": "Smart-UPS 3000", "manufacturer": apc, "category": ups,
                                                        "type": 1, "height_of_device": 2})
    wh = find_or_create(t, "warehouses", "name", {"name": "Head office storeroom"})
    holder = find_or_create(t, "assetholders", "name", {"name": "Example Trading Ltd"})
    people = ["Ana Silva", "Ben Okafor", "Chloe Martin", "Diego Ruiz", "Emma Novak"]
    bo = [("LT-0001", m_lat, "SN-LAT-48213", "in use"), ("LT-0002", m_tp, "SN-TP-77120", "in use"),
          ("LT-0003", m_lat, "SN-LAT-48250", "in progress"), ("MO-0001", m_mon, "SN-MON-30911", "in use"),
          ("MO-0002", m_mon, "SN-MON-30912", "new"), ("LT-0004", m_tp, "SN-TP-77188", "in service")]
    st, d = req("GET", "/api/back-office-assets/", token=t)
    have = {a.get("barcode") for a in d.get("results", [])}
    for i, (bc, model, sn, status) in enumerate(bo):
        if bc in have:
            continue
        data = {"barcode": bc, "sn": sn, "model": model, "region": region, "warehouse": wh, "status": status,
                "hostname": bc.lower(), "remarks": f"Assigned to {people[i % len(people)]}", "price": 1200 if "LT" in bc else 420,
                "price_currency": "EUR", "property_of": holder}
        st, r = req("POST", "/api/back-office-assets/", data, t)
        print("bo", bc, st, r if st not in (200, 201) else r.get("id"))
    dc = find_or_create(t, "data-centers", "name", {"name": "Main data center", "visualization_cols_num": 10,
                                                     "visualization_rows_num": 6})
    room = find_or_create(t, "server-rooms", "name", {"name": "Room A", "data_center": dc})
    rack = find_or_create(t, "racks", "name", {"name": "A01", "server_room": room, "max_u_height": 42,
                                                "orientation": 1, "visualization_col": 2, "visualization_row": 2})
    rack2 = find_or_create(t, "racks", "name", {"name": "A02", "server_room": room, "max_u_height": 42,
                                                 "orientation": 1, "visualization_col": 3, "visualization_row": 2})
    st, d = req("GET", "/api/data-center-assets/", token=t)
    have = {a.get("hostname") for a in d.get("results", [])}
    dca = [("app-01", m_r760, rack, 30, "SN-R760-0101"), ("app-02", m_r760, rack, 27, "SN-R760-0102"),
           ("db-01", m_r760, rack, 24, "SN-R760-0201"), ("ups-01", m_ups, rack, 2, "SN-UPS-9001"),
           ("backup-01", m_r760, rack2, 20, "SN-R760-0301")]
    for host, model, rk, pos, sn in dca:
        if host in have:
            continue
        data = {"hostname": host, "model": model, "rack": rk, "position": pos, "orientation": 1, "sn": sn,
                "barcode": "DC-" + sn[-4:], "status": "in use" if host != "backup-01" else "new",
                "production_year": 2025, "property_of": holder}
        st, r = req("POST", "/api/data-center-assets/", data, t)
        print("dc", host, st, r if st not in (200, 201) else r.get("id"))


def web_login(pg, user, pw):
    pg.goto(BASE + "/login/", wait_until="networkidle")
    pg.locator("input[name=username]").fill(user)
    pg.locator("input[name=password]").fill(pw)
    pg.locator("input[name=password]").press("Enter")
    pg.wait_for_load_state("networkidle")
    time.sleep(1)


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "token":
        st, d = req("POST", "/api-token-auth/", {"username": args[0], "password": args[1]}, form=True)
        print(st, d if st != 200 else "token ok")
    elif mode == "call":
        user, pw, method, path = args[:4]
        data = json.loads(args[4]) if len(args) > 4 else None
        st, d = req(method, path, data, token(user, pw))
        print(st, json.dumps(d, ensure_ascii=False)[:1500] if not isinstance(d, bytes) else d)
    elif mode == "seed":
        seed(token(*args[:2]))
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=["--lang=en-US"])
            pg = b.new_page(viewport={"width": 1400, "height": 860}, locale="en-US")
            hosts = set()
            pg.on("request", lambda r: hosts.add(urllib.parse.urlsplit(r.url).netloc))
            user, pw = args[:2]
            if user != "-":
                web_login(pg, user, pw)
            if mode == "login":
                print(pg.url)
                print(text(pg)[:1500])
            elif mode == "shot":
                path, out = args[2:4]
                pg.goto(BASE + path, wait_until="networkidle")
                time.sleep(2)
                print(pg.url)
                print(text(pg)[:800])
                pg.screenshot(path=out)
            elif mode == "attach":
                path, f = args[2:4]
                pg.goto(BASE + path, wait_until="networkidle")
                pg.locator("input[type=file]").first.set_input_files(f)
                pg.locator("form:has(input[type=file]) [type=submit]").first.click()
                pg.wait_for_load_state("networkidle")
                time.sleep(1)
                print(pg.url)
                links = pg.locator("a[href*='/attachment/']")
                for i in range(links.count()):
                    print("link", links.nth(i).get_attribute("href"))
            elif mode == "crawl":
                seen, todo = set(), ["/"]
                while todo and len(seen) < 400:
                    path = todo.pop(0)
                    if path in seen:
                        continue
                    seen.add(path)
                    try:
                        pg.goto(BASE + path, wait_until="domcontentloaded", timeout=30000)
                    except Exception:
                        continue
                    for h in pg.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))"):
                        u = urllib.parse.urlsplit(urllib.parse.urljoin(BASE + path, h))
                        if u.netloc != urllib.parse.urlsplit(BASE).netloc or not u.path or "logout" in u.path:
                            continue
                        q = u.path + ("?" + u.query if u.query else "")
                        if q not in seen and q not in todo and (path == "/" or u.path.count("/") <= 4):
                            todo.append(q)
                print("collected", len(seen))
                opener = urllib.request.build_opener(type("NoRedirect", (urllib.request.HTTPRedirectHandler,), {
                    "redirect_request": lambda *a, **k: None})())
                open_ = []
                for path in sorted(seen):
                    try:
                        r = opener.open(BASE + path, timeout=30)
                        code, loc = r.status, ""
                    except urllib.error.HTTPError as e:
                        code, loc = e.code, e.headers.get("Location", "")
                    except Exception as e:
                        code, loc = "ERR", str(e)[:60]
                    if not (code in (301, 302) and "/login/" in loc) and code not in (401, 403, 404):
                        open_.append((path, code, loc))
                print("reachable without a session:", len(open_))
                for x in open_:
                    print("  ", x)
            elif mode == "hosts":
                for path in args[2:]:
                    pg.goto(BASE + path, wait_until="networkidle")
                    time.sleep(1)
                    print(path, "->", pg.url)
                print("hosts:", sorted(hosts))
            b.close()


if __name__ == "__main__":
    main()
