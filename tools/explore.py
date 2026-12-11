"""Generic page explorer for packaging tests.
Usage: explore.py <url> <out.png> [storage_state.json]
Prints final URL, title, inputs, visible buttons/links and the first lines of text; saves a screenshot.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

url, shot = sys.argv[1], sys.argv[2]
state = sys.argv[3] if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US", storage_state=state)
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:160]))
    pg.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:160]))
    r = pg.goto(url, wait_until="networkidle", timeout=60000); time.sleep(2)
    print("status", r.status if r else None, "->", pg.url, "|", pg.title())
    print("inputs:", pg.eval_on_selector_all("input,select,textarea",
          "e => e.filter(x => x.type !== 'hidden').map(x => [x.tagName, x.name, x.id, x.type, x.placeholder].join('|'))"))
    print("buttons:", [t.strip() for t in pg.locator("button:visible, input[type=submit]:visible").all_inner_texts() if t.strip()][:25])
    print("links:", [t.strip() for t in pg.locator("a:visible").all_inner_texts() if t.strip()][:30])
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:60])
    print("errors:", errs[:8])
    pg.screenshot(path=shot, full_page=True)
    b.close()
