"""farmOS UI test. Usage: farmos_test.py <step> <outdir> <pw_file> [arg]
Steps: login_bad | login [user] | look <path> | fields <path> | form <path>|<json fields>|<submit text>
Base URL: FO_URL (default http://172.21.78.227:18115). Sessions in <outdir>/<user>.json.
Set NO_LOGIN=1 for look / fields; AS=<user> picks a saved session (default admin).
"""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ.get("FO_URL", "http://172.21.78.227:18115")
PW = open(pwfile, encoding="utf-8").read().strip()
os.makedirs(out, exist_ok=True)


def dump(pg, name, n=60):
    time.sleep(1.5)
    print("url:", pg.url, "title:", pg.title())
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:n])
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=False)


def fields(pg):
    print(pg.eval_on_selector_all(
        "input, select, textarea, button",
        "e => e.filter(x => x.offsetParent !== null).map(x => [x.tagName, x.type, x.name, x.id, (x.value||'').slice(0,30), (x.innerText||'').slice(0,30)])"))


def setv(pg, sel, val):
    el = pg.locator(sel).first
    if el.is_visible():
        el.fill(val)
    else:
        el.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})); }", val)


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:40] or "home"


with sync_playwright() as p:
    b = p.chromium.launch()

    def ctx(state=None):
        return b.new_context(viewport={"width": 1366, "height": 860}, locale="en-US",
                             storage_state=state if state and os.path.exists(state) else None)

    def session():
        if os.environ.get("NO_LOGIN"):
            return ctx()
        return ctx(os.path.join(out, os.environ.get("AS", "admin") + ".json"))

    if step in ("login", "login_bad"):
        user = arg or "admin"
        c = ctx(); pg = c.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text[:150]) if m.type == "error" else None)
        pg.goto(B + "/user/login", wait_until="networkidle")
        pg.fill("#edit-name", user)
        pg.fill("#edit-pass", PW if step == "login" else "not-the-password")
        pg.click("#edit-submit")
        pg.wait_for_load_state("networkidle")
        dump(pg, step + "_" + user, 50)
        print("console errors:", errs[:5])
        if step == "login":
            c.storage_state(path=os.path.join(out, user + ".json"))

    elif step == "look":
        c = session(); pg = c.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text[:150]) if m.type == "error" else None)
        r = pg.goto(B + arg, wait_until="networkidle")
        print("status:", r.status if r else None)
        dump(pg, "look_" + slug(arg), 80)
        print("console errors:", errs[:5])

    elif step == "fields":
        c = session(); pg = c.new_page()
        pg.goto(B + arg, wait_until="networkidle")
        print("url:", pg.url)
        fields(pg)

    elif step == "harvest":
        # arg: <photo path> ; adds a plant asset in land asset 1, then a harvest log
        # for it with a quantity and a photo
        c = session(); pg = c.new_page()
        open_all = "document.querySelectorAll('details').forEach(d => d.open = true)"
        pg.goto(B + "/asset/add/plant", wait_until="networkidle")
        pg.fill("#edit-name-0-value", "Jasmine Rice 2026")
        pg.fill("#edit-plant-type-0-target-id", "Jasmine rice")
        pg.keyboard.press("Escape")
        pg.click("#gin-sticky-edit-submit")
        pg.wait_for_load_state("networkidle")
        aid = re.search(r"/asset/(\d+)", pg.url).group(1)
        print("plant asset:", pg.url)
        pg.goto(f"{B}/log/add/harvest?asset={aid}", wait_until="networkidle")
        pg.evaluate(open_all)
        pg.fill("#edit-name-0-value", "First rice harvest")
        setv(pg, "#edit-location-0-target-id", "North Rice Field (1)")
        setv(pg, "#edit-notes-0-value", "Dry weather, good grain fill.")
        print("quantity types:", pg.eval_on_selector_all("#edit-quantity-actions-bundle option", "e => e.map(x => x.value + '=' + x.innerText)"))
        pg.click("a[href='#edit-quantity-field-group']"); time.sleep(0.5)
        if pg.locator("#edit-quantity-actions-bundle").count():
            pg.select_option("#edit-quantity-actions-bundle", "standard")
        pg.click("#edit-quantity-actions-ief-add")
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        pg.evaluate(open_all)
        qf = pg.eval_on_selector_all("[name^='quantity[form]']", "e => e.map(x => [x.tagName, x.type, x.name, x.id])")
        print("quantity form:", qf)
        for tag, typ, name, _id in qf:
            if name.endswith("[value][0][decimal]"):
                setv(pg, f"[name='{name}']", "850")
            elif "units" in name and typ == "text":
                setv(pg, f"[name='{name}']", "kg")
            elif name.endswith("[measure]") and tag == "SELECT":
                pg.select_option(f"[name='{name}']", "weight")
        btn = pg.locator("[name^='ief-add-submit'], [data-drupal-selector*='inline-entity-form-actions-ief-add-save']")
        print("ief save buttons:", btn.count())
        if btn.count():
            btn.first.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
        pg.click("a[href='#edit-file-field-group']"); time.sleep(0.5)
        pg.evaluate(open_all)
        pg.set_input_files("#edit-image-0-upload", arg)
        pg.wait_for_load_state("networkidle"); time.sleep(3)
        pg.click("#gin-sticky-edit-submit")
        pg.wait_for_load_state("networkidle")
        dump(pg, "harvest_log", 70)
        print("images:", pg.eval_on_selector_all("img", "e => e.map(x => x.getAttribute('src')).filter(s => s.includes('files'))"))

    elif step == "form":
        # arg: <path>|{"#selector": "value", ...}|<submit button selector>
        path, data, submit = arg.split("|", 2)
        c = session(); pg = c.new_page()
        pg.goto(B + path, wait_until="networkidle")
        for sel, val in json.loads(data).items():
            el = pg.locator(sel).first
            tag = el.evaluate("e => e.tagName + ':' + (e.type||'')")
            if not el.is_visible():
                el.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})); }", val)
            elif tag.startswith("SELECT"):
                el.select_option(label=val)
            elif tag.endswith("checkbox") or tag.endswith("radio"):
                el.check() if val else el.uncheck()
            else:
                el.fill(val)
        pg.locator(submit).first.click()
        pg.wait_for_load_state("networkidle")
        dump(pg, "form_" + slug(path), 60)
        msgs = pg.eval_on_selector_all("[role=alert], .messages", "e => e.map(x => x.innerText.trim())")
        print("messages:", msgs)

    b.close()
