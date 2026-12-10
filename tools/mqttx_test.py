"""MQTTX Web functional test against a LAN broker (ws). Run with apify/.venv python.
usage: mqttx_test.py <app-url> <broker-host> [shots]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
APP, BROKER = sys.argv[1], sys.argv[2]
SHOTS = len(sys.argv) > 3
out = Path("apps/plainkit-mqttx/screenshots")
if SHOTS:
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.png"): f.unlink()
def vis(pg):
    for e in pg.query_selector_all('input,button,textarea'):
        if e.is_visible(): print('  ', e.evaluate("e=>e.tagName+' '+(e.className||'').toString().slice(0,50)+' | '+(e.innerText||e.placeholder||e.value||'').replace(/\s+/g,' ').slice(0,40)"))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    pg.goto(APP, wait_until="networkidle"); pg.wait_for_timeout(2000)
    if SHOTS: pg.screenshot(path=str(out / "01-start.png"))
    pg.click('button:has-text("New Connection")'); pg.wait_for_timeout(1500)
    ins = pg.locator('input.el-input__inner')
    ins.nth(0).fill("Home broker"); ins.nth(2).fill(BROKER)
    if SHOTS: pg.screenshot(path=str(out / "02-new-connection.png"))
    pg.locator(':text-is("Connect"):visible').first.click(); pg.wait_for_timeout(4000)
    print('after connect:', pg.inner_text('body')[:120].replace('\n', ' | '))
    pg.click('button.new-subs-btn'); pg.wait_for_timeout(1500)
    dlg = pg.locator('.el-dialog:visible').first
    dlg.locator('textarea.el-textarea__inner').first.fill('home/#')
    dlg.locator('button.confirm-button').click(); pg.wait_for_timeout(1500)
    pg.fill('input[placeholder="Topic"]', 'home/livingroom/temperature')
    pg.locator('.monaco-editor .view-lines').last.click(); pg.keyboard.press('Control+A'); pg.keyboard.press('Delete')
    pg.keyboard.insert_text('{"temperature": 21.5, "unit": "C"}'); pg.wait_for_timeout(500)

    send = pg.locator('[class*=send-btn], .send-btn, a[class*=send]').first
    send.click(); pg.wait_for_timeout(3000)
    body = pg.inner_text('body')
    print('received?', body.count('21.5'), '|', body[:600].replace('\n', ' | '))
    if SHOTS: pg.screenshot(path=str(out / "03-publish-subscribe.png"))
    b.close()
