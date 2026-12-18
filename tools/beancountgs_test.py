"""beancount-gs package checks against a running install (pass Ledger and Secret from login/admin-password.txt).

python beancountgs_test.py api  <base> <ledger> <secret>              -> anonymous and wrong-secret calls are refused,
                                                                          other ledger names cannot be created
python beancountgs_test.py seed <base> <ledger> <secret>              -> adds a month of made-up household entries
python beancountgs_test.py ui   <base> <ledger> <secret> [shots_dir]  -> signs in on the page, adds an entry with the
                                                                          form, opens accounts, stats and calendar;
                                                                          prints every request to another site
python beancountgs_test.py token <base> <ledger> <secret>             -> prints only whether the secret opens the ledger
"""
import json, sys, urllib.error, urllib.request
from pathlib import Path


def call(base, method, path, body=None, lid=None):
    h = {"Content-Type": "application/json"}
    if lid:
        h["ledgerId"] = lid
    req = urllib.request.Request(base + path, data=json.dumps(body).encode() if body is not None else None,
                                 method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        return e.code, {"raw": e.read().decode()[:200]}


def open_ledger(base, name, secret):
    st, d = call(base, "POST", "/api/ledger", {"ledgerName": name, "secret": secret})
    return d.get("data", {}).get("ledgerId") if d.get("code") == 200 else None, d.get("code")


def api(base, name, secret):
    for path in ["/api/auth/account/all", "/api/auth/transaction?type=", "/api/auth/file/dir",
                 "/api/auth/stats/total"]:
        print(f"anon GET {path} -> code {call(base, 'GET', path)[1].get('code')}")
    print("public ledger list ->", [(x["title"], x["createDate"]) for x in call(base, "GET", "/api/ledger")[1]["data"]])
    print("public server config ->", call(base, "GET", "/api/config")[1]["data"])
    lid, code = open_ledger(base, name, secret + "x")
    print("wrong secret -> code", code, "token" if lid else "no token")
    lid, code = open_ledger(base, "intruder", "anything-at-all-123")
    print("other ledger name -> code", code, "token" if lid else "no token")
    print("ledger list after that ->", [x["title"] for x in call(base, "GET", "/api/ledger")[1]["data"]])
    st, d = call(base, "POST", "/api/config", {"secret": "guess", "startDate": "1970-01-01", "dataPath": "/tmp/x",
                                                "operatingCurrency": "USD", "openingBalances": "Equity:X",
                                                "isBak": True})
    print("server setup with a guessed secret -> code", d.get("code"))
    lid, code = open_ledger(base, name, secret)
    print("right secret -> code", code, "token" if lid else "no token")
    st, d = call(base, "GET", "/api/auth/account/all", lid=lid)
    print("accounts with token -> code", d.get("code"), len(d.get("data") or []), "accounts")
    st, d = call(base, "GET", "/api/auth/account/all", lid=lid[:-2] + ("00" if lid[-2:] != "00" else "11"))
    print("accounts with a changed token -> code", d.get("code"))


ENTRIES = [  # date, payee, desc, debit account, credit account, amount
    ("2026-11-30", "", "Opening balance", "Assets:Flow:Bank:ICBC:工商银行", "Equity:OpeningBalances", 20000),
    ("2026-11-30", "", "Opening balance", "Assets:Flow:EBank:AliPay:支付宝", "Equity:OpeningBalances", 1500),
    ("2026-11-30", "", "Opening balance", "Assets:Flow:Cash:现金", "Equity:OpeningBalances", 600),
    ("2026-11-01", "Sunrise Rentals", "November rent", "Expenses:Life:House:Rent:房租", "Assets:Flow:Bank:ICBC:工商银行", 3200),
    ("2026-11-04", "Green Market", "Weekly fruit", "Expenses:Life:Food:Fruit:水果", "Assets:Flow:Cash:现金", 38),
    ("2026-11-09", "City Power", "Electricity bill", "Expenses:Life:House:Electricity:用电", "Assets:Flow:Bank:ICBC:工商银行", 187.6),
    ("2026-11-10", "Example Corp", "November salary", "Assets:Flow:Bank:ICBC:工商银行", "Income:Work:Salary:工作收入", 15000),
    ("2026-11-15", "Noodle House", "Lunch", "Expenses:Life:Food:Meal:午餐", "Assets:Flow:EBank:AliPay:支付宝", 36),
    ("2026-11-22", "Rail Co", "Train to the coast", "Expenses:Life:Travel:Train:火车", "Assets:Flow:EBank:AliPay:支付宝", 268),
    ("2026-11-28", "Example Corp", "Year-end bonus", "Assets:Flow:Bank:ICBC:工商银行", "Income:Work:Bonus:奖金", 3000),
    ("2026-12-01", "Sunrise Rentals", "December rent", "Expenses:Life:House:Rent:房租", "Assets:Flow:Bank:ICBC:工商银行", 3200),
    ("2026-12-02", "Corner Cafe", "Latte", "Expenses:Life:Food:Coffee:咖啡", "Assets:Flow:EBank:AliPay:支付宝", 18),
    ("2026-12-03", "Metro", "Monthly pass", "Expenses:Life:Travel:Bus:公交地铁", "Assets:Flow:EBank:AliPay:支付宝", 120),
    ("2026-12-05", "Green Market", "Weekly fruit", "Expenses:Life:Food:Fruit:水果", "Assets:Flow:Cash:现金", 46.5),
    ("2026-12-06", "City Power", "Electricity bill", "Expenses:Life:House:Electricity:用电", "Assets:Flow:Bank:ICBC:工商银行", 213.4),
    ("2026-12-08", "Noodle House", "Lunch with team", "Expenses:Life:Food:Meal:午餐", "Assets:Flow:EBank:AliPay:支付宝", 68),
    ("2026-12-10", "Example Corp", "December salary", "Assets:Flow:Bank:ICBC:工商银行", "Income:Work:Salary:工作收入", 15000),
    ("2026-12-11", "Book Nook", "Two paperbacks", "Expenses:Life:Hobby:Book:图书", "Liabilities:Life:CreditCard:信用卡", 89),
    ("2026-12-13", "Water Works", "Water bill", "Expenses:Life:House:Water:用水", "Assets:Flow:Bank:ICBC:工商银行", 57.2),
    ("2026-12-14", "Taxi", "Ride home", "Expenses:Life:Travel:Taxi:出租车", "Assets:Flow:EBank:AliPay:支付宝", 35),
    ("2026-12-15", "Green Market", "Weekly fruit", "Expenses:Life:Food:Fruit:水果", "Assets:Flow:Cash:现金", 52),
    ("2026-12-16", "Shoe Stop", "Running shoes", "Expenses:Life:Shopping:Shoe:鞋", "Liabilities:Life:CreditCard:信用卡", 399),
    ("2026-12-17", "Mobile Co", "Phone plan", "Expenses:Life:Subscribe:Mobile:手机话费", "Assets:Flow:EBank:AliPay:支付宝", 58),
    ("2026-12-18", "Noodle House", "Dinner", "Expenses:Life:Food:Meal:晚餐", "Assets:Flow:EBank:AliPay:支付宝", 42),
]


def seed(base, name, secret):
    lid, code = open_ledger(base, name, secret)
    assert lid, code
    for date, payee, desc, debit, credit, amount in ENTRIES:
        entries = [{"account": debit, "number": amount, "currency": "CNY"}]
        entries.append({"account": credit} if credit.startswith("Equity:") else
                       {"account": credit, "number": -amount, "currency": "CNY"})
        st, d = call(base, "POST", "/api/auth/transaction",
                     {"date": date, "payee": payee, "desc": desc, "entries": entries}, lid=lid)
        print(date, desc, "->", d.get("code"))


def ui(base, name, secret, shots=None):
    from playwright.sync_api import sync_playwright
    out = Path(shots) if shots else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    ext = set()

    def shot(pg, fname):
        if out:
            pg.screenshot(path=str(out / fname))

    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800}, locale="zh-CN")
        pg.on("request", lambda r: ext.add(r.url.split("?")[0]) if not r.url.startswith(base)
              and not r.url.startswith("data:") else None)
        pg.goto(base + "/", wait_until="networkidle")
        pg.get_by_text(name, exact=True).first.click()
        pg.fill("#add-account-form_secret", secret)
        pg.wait_for_timeout(500)
        shot(pg, "01-sign-in.png")
        pg.fill("#add-account-form_secret", secret + "x")
        pg.get_by_role("button", name="创建/进入个人账本").click()
        pg.wait_for_timeout(1500)
        print("wrong secret on the page -> still on", pg.url.split("#")[1],
              "| token stored:", pg.evaluate("!!localStorage.getItem('ledgerId')"))
        pg.fill("#add-account-form_secret", secret)
        pg.get_by_role("button", name="创建/进入个人账本").click()
        pg.wait_for_url("**/web/#/", timeout=15000)
        pg.wait_for_timeout(2000)
        print("signed in ->", pg.url.split("#")[1])
        # add one entry with the form
        pg.get_by_role("button", name="form 记账").click()
        pg.wait_for_timeout(800)
        pg.fill("#payee", "Corner Cafe")
        pg.fill("#desc", "Flat white and a croissant")
        for i, (acc, num) in enumerate([("咖啡", "26.5"), ("支付宝", "-26.5")]):
            pg.get_by_role("button", name="plus 添加账目").click()
            pg.wait_for_timeout(300)
            pg.click(f"#entries_{i}_account")
            pg.keyboard.type(acc)
            pg.wait_for_timeout(500)
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(300)
            pg.fill(f"#entries_{i}_number", num)
        pg.locator("#desc").click()
        shot(pg, "03-new-entry.png")
        pg.get_by_role("button", name="保 存").click()
        try:  # the list reloads through bean-query, slow under emulation
            pg.get_by_text("Flat white and a croissant").first.wait_for(timeout=60000)
            pg.locator(".ant-spin-spinning").first.wait_for(state="hidden", timeout=60000)
            added = True
        except Exception:
            added = False
        pg.wait_for_timeout(1000)
        print("entry added with the form ->", added)
        shot(pg, "02-month.png")
        for path, fname, word in [("#/account", "04-accounts.png", "支付宝"), ("#/stats", "05-stats.png", "支出"),
                                  ("#/events", None, "事件")]:
            pg.goto(base + "/web/" + path)
            pg.wait_for_timeout(3000)
            try:
                pg.locator(".ant-spin-spinning").first.wait_for(state="hidden", timeout=60000)
            except Exception:
                pass
            if path == "#/account":
                pg.get_by_text("现金流账户").first.click()
                pg.wait_for_timeout(1000)
            print(path, "->", word in pg.inner_text("body"))
            if fname:
                shot(pg, fname)
        pg.goto(base + "/web/#/")
        pg.wait_for_timeout(2000)
        pg.get_by_text("日历", exact=True).first.click()
        pg.wait_for_timeout(2000)
        shot(pg, "06-calendar.png")
        lid = pg.evaluate("localStorage.getItem('ledgerId')")
        print("token kept in the browser ->", bool(lid))
        b.close()
    print("requests to other sites:", sorted(ext) or "none")


if __name__ == "__main__":
    mode, base, name, secret = sys.argv[1:5]
    if mode == "api":
        api(base, name, secret)
    elif mode == "seed":
        seed(base, name, secret)
    elif mode == "ui":
        ui(base, name, secret, sys.argv[5] if len(sys.argv) > 5 else None)
    elif mode == "token":
        print("secret opens the ledger:", bool(open_ledger(base, name, secret)[0]))
