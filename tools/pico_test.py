"""PicoClaw functional test over the LAN IP. usage: pico_test.py <url> <step> [shots]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
URL, STEP = sys.argv[1].rstrip('/'), sys.argv[2]
LLM = "http://172.21.78.227:18080/v1"  # LocalAI on the same host
SHOTS = len(sys.argv) > 3
PW = "Plainkit-Test-2026"
out = Path("apps/plainkit-picoclaw/screenshots")
def dump(pg, n=900):
    print('---', pg.url, pg.inner_text('body')[:n].replace('\n', ' | '))
    for e in pg.query_selector_all('input,button,textarea,select,a[href]'):
        if e.is_visible(): print('  ', e.evaluate("e=>e.tagName+' '+(e.name||e.id||'')+' '+(e.type||'')+' '+(e.getAttribute('href')||'')+' | '+(e.innerText||e.placeholder||e.getAttribute('aria-label')||'').replace(/\s+/g,' ').slice(0,50)"))
def shot(pg, name):
    if SHOTS: pg.screenshot(path=str(out / name))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    if SHOTS:
        out.mkdir(parents=True, exist_ok=True)
    pg.goto(URL + "/", wait_until="networkidle"); pg.wait_for_timeout(2000)
    if "launcher-setup" in pg.url:
        shot(pg, "01-setup-password.png")
        pg.fill('input[name=password]', PW); pg.fill('input[name=confirm]', PW); pg.click('button[type=submit]'); pg.wait_for_timeout(2500)
    if pg.locator('input[type=password]').count():
        pg.fill('input[type=password]', PW); pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
    if pg.locator('button:has-text("Skip tour")').count():
        pg.click('button:has-text("Skip tour")'); pg.wait_for_timeout(800)
    if STEP == "explore":
        dump(pg)
    if STEP == "models":
        pg.goto(URL + "/models", wait_until="networkidle"); pg.wait_for_timeout(2000); dump(pg, 1500)
        pg.screenshot(path=r"C:/Users/xieto/AppData/Local/Temp/pf/pico_models.png")
    if STEP in ("add", "all"):
        pg.goto(URL + "/models", wait_until="networkidle"); pg.wait_for_timeout(1500)
        pg.click('button:has-text("Add Model")'); pg.wait_for_timeout(1500)
        dlg = pg.locator('[role=dialog]', has_text='Add Custom Model').first
        dlg.locator('input[placeholder="e.g. my-gpt4"]').fill("nas-qwen3")
        dlg.locator('button:has-text("Select a provider")').click(); pg.wait_for_timeout(800)
        pg.locator('[role=option]', has_text="OpenAI").first.click(); pg.wait_for_timeout(1200)
        dlg.locator('input:not([type=password])').nth(1).fill("qwen3-0.6b")
        dlg.locator('input[type=password]').fill("local-no-key")
        dlg.locator('input:not([type=password])').nth(2).fill(LLM)
        dlg.locator('button:has-text("Test Connection")').click(); pg.wait_for_timeout(1500)
        t = pg.locator('[role=dialog]', has_text='Test Model Connectivity').first
        t.locator('button:has-text("Test Connection")').click()
        for _ in range(40):
            pg.wait_for_timeout(3000)
            res = t.inner_text()
            if any(w in res.lower() for w in ("success", "fail", "error", "reachable in", "ms")) and "Testing" not in res:
                break
        print('test:', res.replace(chr(10), ' | ')[:500])
        shot(pg, "02-test-connection.png")
        t.locator('button:has-text("Cancel"), button:has-text("Close")').first.click(); pg.wait_for_timeout(800)
        dlg.locator('button:has-text("Add Model")').click(); pg.wait_for_timeout(2500)
    if STEP in ("chat", "all"):
        pg.goto(URL + "/", wait_until="networkidle"); pg.wait_for_timeout(2000)
        if pg.locator('button:has-text("Skip tour")').count():
            pg.click('button:has-text("Skip tour")'); pg.wait_for_timeout(800)
        if pg.get_by_text("Select model", exact=True).count():
            pg.get_by_text("Select model", exact=True).first.click(); pg.wait_for_timeout(800)
            print('model options:', [o.inner_text() for o in pg.locator('[role=option],[role=menuitem],[role=menuitemradio]').all()][:20])
            pg.locator('[role=option],[role=menuitem],[role=menuitemradio]', has_text="nas-qwen3").first.click(); pg.wait_for_timeout(2000)
        if pg.locator('button:has-text("Start Gateway")').count():
            pg.click('button:has-text("Start Gateway")'); pg.wait_for_timeout(8000)
        box = pg.locator('textarea').first
        box.fill("In two short sentences: why keep backups of a NAS?"); box.press("Enter")
        for i in range(72):
            pg.wait_for_timeout(5000)
            txt = pg.inner_text('main') if pg.locator('main').count() else pg.inner_text('body')
            if i > 2 and not any(w in txt for w in ("Preparing response", "Thinking...")):
                pg.wait_for_timeout(3000); txt = pg.inner_text('main'); break
        print('chat:', txt[-900:].replace(chr(10), ' | '))
        shot(pg, "03-chat.png")
    b.close()
