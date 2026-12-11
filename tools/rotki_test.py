"""rotki functional test via LAN IP.
Usage: rotki_test.py <step> <outdir>
Steps:
  setup   create a local account through the 4-step wizard, screenshots
  use     add manual balances, check the dashboard and the settings, screenshots
  check   after reinstall: sign in from a fresh browser, balances still there
"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18091"
step, out = sys.argv[1], sys.argv[2]
USER, PW = "nasuser", "NasRotki2026!x"
os.makedirs(out, exist_ok=True)


def visible(pg):
    ins = pg.eval_on_selector_all(
        "input,textarea", "e=>e.filter(x=>x.offsetParent!==null&&x.type!=='hidden').map(x=>(x.name||x.id||'')+'|'+x.type+'|'+(x.getAttribute('aria-label')||x.placeholder||''))")
    btns = pg.eval_on_selector_all(
        "button", "e=>e.filter(x=>x.offsetParent!==null).map(x=>x.innerText.trim().split('\\n')[0]).filter(t=>t)")
    return ins, btns


def click(pg, text, exact=False):
    pg.get_by_role("button", name=text, exact=exact).first.click(); time.sleep(3)


def login(pg):
    pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(3)
    pg.locator("input:not([type]):visible, input[type=text]:visible").first.fill(USER)
    pg.locator("input[type=password]:visible").first.fill(PW)
    pg.screenshot(path=f"{out}/x-login.png")
    click(pg, "Continue")
    pg.wait_for_url("**/dashboard**", timeout=120000); time.sleep(5)


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()

    if step == "probe":
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(3)
        print(visible(pg))

    if step == "setup":
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/01-welcome.png")
        click(pg, "Create new account")
        print("premium step:", visible(pg))
        pg.screenshot(path=f"{out}/x-premium.png")
        click(pg, "Continue")
        print("credentials step:", visible(pg))
        pw = pg.locator("input[type=password]")
        pg.locator("input:not([type]), input[type=text]").first.fill(USER)
        pw.nth(0).fill(PW); pw.nth(1).fill(PW)
        pg.get_by_text("rotki saves all user data locally").click(); time.sleep(1)
        pg.screenshot(path=f"{out}/02-credentials.png")
        click(pg, "Continue")
        print("analytics step:", visible(pg))
        pg.screenshot(path=f"{out}/x-analytics.png")
        if pg.locator("input[type=checkbox]").first.is_checked():
            pg.get_by_text("Submit anonymous usage analytics").click(); time.sleep(1)
        print("analytics checked:", pg.locator("input[type=checkbox]").first.is_checked())
        click(pg, "Create")
        pg.wait_for_url("**/dashboard**", timeout=180000); time.sleep(8)
        print("after create ->", pg.url)
        pg.screenshot(path=f"{out}/03-dashboard.png")

    if step == "use":
        login(pg)
        print("dashboard ->", pg.url)
        # the browser session cookie also authorizes the REST API the web UI uses
        body = {"async_query": False, "balances": [
            {"asset": "BTC", "label": "Cold wallet", "amount": "0.25", "location": "blockchain", "balance_type": "asset", "tags": None},
            {"asset": "ETH", "label": "Hardware wallet", "amount": "3", "location": "blockchain", "balance_type": "asset", "tags": None},
            {"asset": "EUR", "label": "Savings account", "amount": "1500", "location": "banks", "balance_type": "asset", "tags": None},
        ]}
        r = pg.request.put(BASE + "/api/1/balances/manual", data=body)
        print("add manual balances:", r.status, str(r.json().get("message"))[:120])
        # the open page keeps its cached state; sign in again in a new browser to see the data
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
        pg = ctx.new_page(); login(pg); time.sleep(5)
        pg.screenshot(path=f"{out}/05-dashboard-total.png")
        pg.goto(BASE + "/#/balances/manual", wait_until="networkidle"); time.sleep(8)
        t = pg.locator("body").inner_text()
        print("labels shown:", [l for l in ("Cold wallet", "Hardware wallet", "Savings account") if l in t])
        pg.screenshot(path=f"{out}/04-manual-balances.png")
        r = pg.request.get(BASE + "/api/1/balances/manual")
        bal = r.json().get("result", {}).get("balances", [])
        print("api balances:", [(x["label"], x["amount"], x.get("usd_value") or x.get("value")) for x in bal])
        pg.goto(BASE + "/#/settings/general", wait_until="networkidle"); time.sleep(4)
        pg.screenshot(path=f"{out}/06-settings.png")

    if step == "check":
        login(pg)
        print("login ->", pg.url)
        r = pg.request.get(BASE + "/api/1/balances/manual")
        bal = r.json().get("result", {}).get("balances", [])
        print("balances after reinstall:", [(x["label"], x["amount"]) for x in bal])
        pg.goto(BASE + "/#/balances/manual", wait_until="networkidle"); time.sleep(8)
        pg.screenshot(path=f"{out}/07-after-reinstall.png")
        anon = b.new_context().request.get(BASE + "/api/1/balances/manual")
        print("API without a session cookie:", anon.status)

    b.close()
