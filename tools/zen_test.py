"""ZenNotes functional test over the LAN IP. usage: zen_test.py <url> <token-file> <step> [shots]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
URL, TOK, STEP = sys.argv[1], open(sys.argv[2]).read().strip(), sys.argv[3]
SHOTS = len(sys.argv) > 4
NOTE = """

Spring tasks for the balcony garden.

- [x] Buy seed potting mix
- [ ] Sow basil and tomatoes
- [ ] Fix the drip line #garden

| Plant | Sow | Harvest |
|---|---|---|
| Basil | March | June |
| Tomato | April | August |
"""
out = Path("apps/plainkit-zennotes/screenshots")
def dump(pg):
    print('---', pg.url, pg.inner_text('body')[:600].replace('\n', ' | '))
    for e in pg.query_selector_all('input,button,textarea,[contenteditable=true]'):
        if e.is_visible(): print('  ', e.evaluate("e=>e.tagName+' '+(e.type||'')+' | '+(e.innerText||e.placeholder||e.getAttribute('aria-label')||'').replace(/\s+/g,' ').slice(0,50)"))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    pg.goto(URL, wait_until="networkidle"); pg.wait_for_timeout(2000)
    if SHOTS:
        out.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*.png"): f.unlink()
        pg.screenshot(path=str(out / "01-sign-in.png"))
    pg.fill('input[placeholder="Enter the server auth token"]', TOK); pg.click('button:has-text("Sign In")'); pg.wait_for_timeout(2500)
    if STEP == "login":
        dump(pg)
    pg.click('button:has-text("Skip setup")'); pg.wait_for_timeout(2500)
    if SHOTS: pg.screenshot(path=str(out / "02-home.png"))
    if STEP in ("note", "all"):
        pg.get_by_role("button", name="New note", exact=True).click(); pg.wait_for_timeout(2500)
        t = pg.locator('input[placeholder="Untitled"]'); t.fill("Garden plan"); t.press("Enter"); pg.wait_for_timeout(1500)
        ed = pg.locator('.cm-content').first; ed.click(); pg.keyboard.press("Control+End")
        if pg.locator('.cm-fat-cursor').count():  # Vim mode is on by default: open a line below in insert mode
            pg.keyboard.press("Escape"); pg.keyboard.type("Go")
        pg.keyboard.insert_text(NOTE.lstrip(chr(10))); pg.keyboard.press("Escape")
        pg.wait_for_timeout(2500)
        pg.click('button:has-text("Split")'); pg.wait_for_timeout(2500)
        if SHOTS: pg.screenshot(path=str(out / "03-note-split.png"))
        print(pg.locator('.cm-content').first.inner_text()[:400])
    if STEP == "main":
        dump(pg); pg.screenshot(path=r"C:/Users/xieto/AppData/Local/Temp/pf/zen2.png")
    b.close()
