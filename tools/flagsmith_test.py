"""Flagsmith functional test via LAN IP. Usage: flagsmith_test.py <step> <outdir> [password_file]"""
import json, os, sys, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18105"
EMAIL = "admin@flagsmith.local"
step, out = sys.argv[1], sys.argv[2]
PW = open(sys.argv[3]).read().strip() if len(sys.argv) > 3 else None
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:200]))
    pg.on("response", lambda r: print("  resp", r.status, r.request.method, r.url[len(BASE):][:90])
          if "/api/" in r.url and r.request.method != "GET" else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, select:visible, textarea:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"), el.get_attribute("id"))
        print("  btns", [t.strip()[:30] for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:40])
        pg.screenshot(path=f"{out}/{tag}.png")

    def login():
        pg.goto(BASE + "/login", wait_until="load"); time.sleep(5)
        pg.locator("input[name=email], input[type=email]").first.fill(EMAIL)
        pg.locator("input[type=password]").first.fill(PW)
        pg.get_by_role("button", name="Log in").first.click()
        time.sleep(5)

    if step == "explore":
        pg.goto(BASE + "/login", wait_until="load"); time.sleep(5)
        dump("login_page")
    elif step == "login":
        login()
        dump("after_login", 2000)
    elif step == "setup":
        ext = set()
        pg.on("request", lambda r: ext.add(r.url.split("/")[2]) if not r.url.startswith(BASE) and r.url.startswith("http") else None)
        login()
        pg.fill("input[name=orgName]", "Home Lab"); pg.get_by_role("button", name="Create Organisation").click(); time.sleep(5)
        dump("after_org", 1500)
        print("EXTERNAL HOSTS:", sorted(ext))
    elif step in ("api", "check"):
        def call(method, path, body=None, headers=None):
            req = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body else None,
                                         headers={"Content-Type": "application/json", **(headers or {})})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return r.status, json.loads(r.read() or b"null")
            except urllib.error.HTTPError as e:
                return e.code, e.read()[:300]
        st, tok = call("POST", "/api/v1/auth/login/", {"email": EMAIL, "password": PW})
        H = {"Authorization": "Token " + tok["key"]}
        st, orgs = call("GET", "/api/v1/organisations/", headers=H)
        org = [o for o in orgs["results"] if o["name"] == "Home Lab"][0]
        print("orgs visible to admin:", [o["name"] for o in orgs["results"]])
        if step == "api":
            st, prj = call("POST", "/api/v1/projects/", {"name": "Home Automation", "organisation": org["id"]}, H); print("project", st)
            st, env = call("POST", "/api/v1/environments/", {"name": "Production", "project": prj["id"]}, H); print("env", st)
            st, feat = call("POST", f"/api/v1/projects/{prj['id']}/features/",
                            {"name": "night_mode", "default_enabled": True, "initial_value": "22:00",
                             "description": "Turn on night mode in the evening"}, H); print("feature", st)
            open(f"{out}/envkey.txt", "w").write(env["api_key"])
        key = open(f"{out}/envkey.txt").read().strip()
        st, flags = call("GET", "/api/v1/flags/", headers={"X-Environment-Key": key})
        print("SDK flags", st, [(f["feature"]["name"], f["enabled"], f["feature_state_value"]) for f in flags])
        ok = any(f["feature"]["name"] == "night_mode" and f["enabled"] and f["feature_state_value"] == "22:00" for f in flags)
        print("CHECK_OK" if ok else "CHECK_FAIL")
        login()
        st, prjs = call("GET", f"/api/v1/projects/?organisation={org['id']}", headers=H)
        pid = prjs[0]["id"]
        pg.goto(f"{BASE}/project/{pid}/environment/{key}/features", wait_until="load"); time.sleep(6)
        dump(f"features_{step}", 800)
    print("errors:", errs[:5])
    b.close()
