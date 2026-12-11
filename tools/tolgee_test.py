"""Tolgee functional test via LAN IP. Usage: tolgee_test.py <step> <outdir> <password_file>"""
import json, os, sys, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18106"
step, out = sys.argv[1], sys.argv[2]
PW = open(sys.argv[3]).read().strip()
os.makedirs(out, exist_ok=True)


def call(method, path, body=None, headers=None, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, method=method, data=data,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            b = r.read()
            return r.status, (b if raw else json.loads(b or b"null"))
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300]


def token(user="admin", pw=PW):
    st, d = call("POST", "/api/public/generatetoken", {"username": user, "password": pw})
    return {"Authorization": "Bearer " + d["accessToken"]}


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    errs, ext = [], set()
    pg.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:200]))
    pg.on("request", lambda r: ext.add(r.url.split("/")[2]) if r.url.startswith("http") and not r.url.startswith(BASE) else None)

    def dump(tag, n=1500):
        print("=====", tag, pg.url)
        print(pg.inner_text("body")[:n])
        for j, el in enumerate(pg.locator("input:visible, textarea:visible").all()):
            print("  in", j, el.get_attribute("type"), el.get_attribute("name"), el.get_attribute("placeholder"))
        print("  btns", [t.strip()[:30] for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:40])
        pg.screenshot(path=f"{out}/{tag}.png")

    def login(pw=PW, user="admin"):
        pg.goto(BASE + "/login", wait_until="load"); time.sleep(5)
        pg.locator("input[name=username]").fill(user)
        pg.locator("input[name=password]").fill(pw)
        pg.locator("button[type=submit]").first.click()
        time.sleep(6)

    if step == "explore":
        pg.goto(BASE + "/login", wait_until="load"); time.sleep(5)
        dump("login_page")
        login()
        dump("after_login", 2500)
    elif step == "data":
        H = token()
        st, orgs = call("GET", "/v2/organizations", headers=H)
        org = orgs["_embedded"]["organizations"][0]
        st, prj = call("POST", "/v2/projects", {
            "name": "Home Lab App", "organizationId": org["id"], "baseLanguageTag": "en",
            "languages": [{"name": "English", "tag": "en", "originalName": "English", "flagEmoji": "🇬🇧"},
                          {"name": "Chinese", "tag": "zh", "originalName": "中文", "flagEmoji": "🇨🇳"},
                          {"name": "Thai", "tag": "th", "originalName": "ไทย", "flagEmoji": "🇹🇭"}]}, H)
        print("project", st, prj.get("id") if isinstance(prj, dict) else prj)
        pid = prj["id"]
        for k, en, zh, th in [("welcome_title", "Welcome home", "欢迎回家", "ยินดีต้อนรับกลับบ้าน"),
                              ("lights_off", "Turn off all lights", "关闭所有灯", "ปิดไฟทั้งหมด"),
                              ("night_mode", "Night mode starts at {time}", "夜间模式从 {time} 开始", None)]:
            tr = {"en": en, "zh": zh}
            if th:
                tr["th"] = th
            st, r = call("POST", f"/v2/projects/{pid}/keys/create", {"name": k, "translations": tr}, H)
            print("key", k, st)
        open(f"{out}/pid.txt", "w").write(str(pid))
        # UI: open the translations view and edit the missing Thai one
        login()
        pg.goto(f"{BASE}/projects/{pid}/translations", wait_until="load"); time.sleep(6)
        dump("translations", 1500)
    elif step == "edit":
        pid = int(open(f"{out}/pid.txt").read())
        login()
        pg.goto(f"{BASE}/projects/{pid}/translations?languages=en&languages=zh&languages=th", wait_until="load"); time.sleep(6)
        sk = pg.get_by_text("SKIP GUIDE")
        if sk.count():
            sk.first.click(); time.sleep(2)
        # night_mode has no Thai translation yet: open its Thai cell and type it in the UI
        row = pg.locator("[data-cy=translations-row]").filter(has_text="night_mode")
        cell = row.locator("[data-cy=translations-table-cell-translation]").filter(has_text="Thai")
        print("cells", row.count(), cell.count())
        cell.first.click(); time.sleep(2)
        ed = pg.locator("[data-cy=global-editor]").first
        ed.click(); pg.keyboard.type("โหมดกลางคืนเริ่มเวลา {time}"); time.sleep(1)
        print("btn data-cy", sorted(set(x for x in pg.eval_on_selector_all("button[data-cy]", "els => els.map(e => e.dataset.cy)"))))
        pg.get_by_role("button", name="Save").first.click(); time.sleep(4)
        dump("edited", 1500)
    elif step == "invite":
        H = token()
        pid = int(open(f"{out}/pid.txt").read())
        st, langs = call("GET", f"/v2/projects/{pid}/languages", headers=H)
        th = [l["id"] for l in langs["_embedded"]["languages"] if l["tag"] == "th"]
        st, inv = call("PUT", f"/v2/projects/{pid}/invite", {"type": "TRANSLATE", "languages": th, "name": "Thai translator"}, H)
        print("invite", st, str(inv)[:160])
        code = inv["code"]
        body = {"name": "Thai translator", "email": "translator@example.com", "password": "Translator-pass-2026"}
        print("signup without code", call("POST", "/api/public/sign_up", body)[0])
        st, r = call("POST", "/api/public/sign_up", {**body, "invitationCode": code}); print("signup with code", st, str(r)[:120])
        H2 = token("translator@example.com", "Translator-pass-2026")
        st, prjs = call("GET", "/v2/projects", headers=H2)
        print("translator projects", st, [p["name"] for p in prjs.get("_embedded", {}).get("projects", [])])
        st, keys = call("GET", f"/v2/projects/{pid}/translations?languages=th", headers=H2)
        print("translator can read", st)
        kid = [k for k in keys["_embedded"]["keys"] if k["keyName"] == "lights_off"][0]["keyId"]
        st, r = call("PUT", f"/v2/projects/{pid}/translations", {"key": "lights_off", "translations": {"zh": "改中文"}}, H2)
        print("translator edits zh (not allowed)", st)
        st, r = call("PUT", f"/v2/projects/{pid}/translations", {"key": "lights_off", "translations": {"th": "ปิดไฟทุกดวง"}}, H2)
        print("translator edits th", st)
    elif step == "check":
        H = token()
        pid = int(open(f"{out}/pid.txt").read())
        st, z = call("GET", f"/v2/projects/{pid}/export?format=JSON&zip=false&languages=zh", headers=H, raw=True)
        print("export zh", st, z[:300].decode("utf-8", "replace") if isinstance(z, bytes) else z)
        st, z = call("GET", f"/v2/projects/{pid}/export?format=JSON&zip=false&languages=th", headers=H, raw=True)
        print("export th", st, z[:300].decode("utf-8", "replace") if isinstance(z, bytes) else z)
        login()
        pg.goto(f"{BASE}/projects/{pid}/translations?languages=en&languages=zh&languages=th", wait_until="load"); time.sleep(6)
        dump(f"translations_{out.rstrip('/').split('/')[-1]}", 1200)
    print("EXTERNAL HOSTS:", sorted(ext))
    print("errors:", errs[:5])
    b.close()
