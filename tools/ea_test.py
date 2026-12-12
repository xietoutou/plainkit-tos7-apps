"""Easy!Appointments UI test. Usage: ui.py <outdir> <user|-> <pw> <seq>  env: URL, START (login path), EMAILSEL
seq: ;-separated steps after login: GO:/path | FILL:sel=val | SEL:css | TEXT (click by exact text) | WAIT | RELOAD | KEY:Enter
     | JS:expression ({SC} for a semicolon) | PICK:sel := label | CHK:sel | UPLOAD:sel := path | SHOT:name
"""
import os, sys, time
from playwright.sync_api import sync_playwright

out, email, pw, seq = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ["URL"]
os.makedirs(out, exist_ok=True)


def dump(pg, name, n=90):
    time.sleep(1.5)
    print("url:", pg.url, "title:", pg.title())
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:n])
    pg.screenshot(path=os.path.join(out, name + ".png"))


def fields(pg):
    print(pg.eval_on_selector_all(
        "input, select, textarea, button",
        "e => e.filter(x => x.offsetParent !== null).map(x => [x.tagName, x.type, x.name, x.id, x.placeholder||'', (x.innerText||x.getAttribute('aria-label')||'').slice(0,30)])"))


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": int(os.environ.get("VW", 1400)), "height": int(os.environ.get("VH", 900))}, locale="en-US", timezone_id=os.environ.get("TZID", "UTC"))
    pg = ctx.new_page()
    errs = []
    ext = set()
    pg.on("request", lambda r: ext.add(r.url[:120]) if not r.url.startswith(B) and r.url.startswith("http") else None)
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
    pg.on("response", lambda r: print("HTTP", r.status, r.request.method, r.url[:140]) if r.status >= 400 else None)
    pg.on("dialog", lambda d: (print("dialog:", d.message), d.accept(os.environ.get("PROMPT", "")) if d.type == "prompt" else d.accept()))
    pg.goto(B + os.environ.get("START", "/"))
    time.sleep(3)
    if os.environ.get("SHOWLOGIN"):
        fields(pg)
    if email != "-":
        pg.locator(os.environ.get("EMAILSEL", "input[type=email]")).first.fill(email)
        pg.locator(os.environ.get("PWSEL", "input[type=password]")).first.fill(pw)
        pg.keyboard.press("Enter")
        time.sleep(4)
    for t in [s for s in seq.split(";") if s]:
        if t == "WAIT":
            time.sleep(3)
        elif t == "RELOAD":
            pg.reload(); time.sleep(4); print("after reload:", pg.url)
        elif t.startswith("GO:"):
            pg.goto(B + t[3:]); time.sleep(3)
        elif t.startswith("FILL:"):
            sel, val = t[5:].split(" := ", 1) if " := " in t else t[5:].split("=", 1); pg.locator(sel).first.fill(val)
        elif t.startswith("TYPE:"):
            pg.keyboard.type(t[5:].replace("{SC}", ";").replace("{NL}", "\n"))
        elif t.startswith("KEY:"):
            pg.keyboard.press(t[4:]); time.sleep(1)
        elif t.startswith("SEL:"):
            pg.locator(t[4:]).first.click(); time.sleep(1.5)
        elif t.startswith("UPLOAD:"):
            sel, path = t[7:].split(" := ", 1); pg.locator(sel).first.set_input_files(path.split("|") if "|" in path else path); time.sleep(2)
        elif t.startswith("PICK:"):
            sel, val = t[5:].split(" := ", 1); pg.locator(sel).first.select_option(label=val); time.sleep(1)
        elif t.startswith("CHK:"):
            pg.locator(t[4:]).first.evaluate("e => e.click()"); time.sleep(0.5)
        elif t.startswith("JS:"):
            print("js:", pg.evaluate(t[3:].replace("{SC}", ";"))); time.sleep(1)
        elif t.startswith("SHOT:"):
            pg.screenshot(path=os.path.join(out, t[5:] + ".png"))
        else:
            pg.get_by_text(t, exact=True).first.click(); time.sleep(1.5)
    dump(pg, "last")
    fields(pg)
    print("isSecureContext:", pg.evaluate("window.isSecureContext"))
    print("errors:", errs[:10])
    print("outbound hosts:", sorted(ext))
    br.close()
