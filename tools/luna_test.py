"""Lunalytics functional test after the setup wizard: log in, add monitors. Run with apify/.venv python."""
import sys
from playwright.sync_api import sync_playwright
B = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:12308"
STEP = sys.argv[2] if len(sys.argv) > 2 else "all"
def dump(pg):
    print('---', pg.url, pg.inner_text('body')[:700].replace('\n', ' | '))
    for e in pg.query_selector_all('input,select,textarea'):
        print('  ', e.evaluate("e=>e.tagName+' '+(e.name||e.id||'')+' '+(e.type||'')+' | '+(e.placeholder||e.value||'')"))
def login(pg):
    pg.goto(B + "/login", wait_until="networkidle")
    pg.fill('#email', 'admin@example.com'); pg.get_by_text('Continue', exact=True).click(); pg.wait_for_timeout(1200)
    pg.fill('input[type=password]', 'Plainkit-2026'); pg.keyboard.press('Enter'); pg.wait_for_timeout(3000)
def open_add(pg):
    pg.get_by_text('Add Monitor', exact=True).first.click(); pg.wait_for_timeout(1200)
def pick_type(pg, t):
    pg.click('#type-dropdown'); pg.wait_for_timeout(400)
    pg.click('#type-' + t.lower()); pg.wait_for_timeout(800)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    login(pg)
    if STEP == "html":
        open_add(pg)
        print(pg.evaluate("""()=>{const el=[...document.querySelectorAll('*')].find(e=>e.childElementCount==0&&e.textContent.trim()=='Monitor Type');let n=el;for(let i=0;i<3;i++)n=n.parentElement;return n.outerHTML.slice(0,2500)}"""))
    if STEP == "create":
        for name, t, fields in [("GitHub", "HTTP", {"#input-url": "https://github.com"}),
                                ("Cloudflare DNS ping", "Ping", {"#input-url": "1.1.1.1"}),
                                ("Google DNS port 53", "TCP", {"#input-host": "8.8.8.8", "#input-port": "53"})]:
            open_add(pg); pick_type(pg, t); pg.fill('#input-name', name)
            for k, v in fields.items(): pg.fill(k, v)
            pg.get_by_text('Create', exact=True).click(); pg.wait_for_timeout(2500)
            print('created', name, '| page:', pg.inner_text('body')[:200].replace(chr(10), ' | '))
    if STEP == "probe":
        for t in ("Ping", "TCP"):
            open_add(pg); pick_type(pg, t); dump(pg); pg.keyboard.press('Escape'); pg.wait_for_timeout(800); pg.reload(wait_until="networkidle")
    b.close()
