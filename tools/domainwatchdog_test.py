"""Checks for the PlainKit Domain Watchdog package against a test install (Playwright and its HTTP client).

python tools/domainwatchdog_test.py anon
python tools/domainwatchdog_test.py login <email> <password> [save]   (browser login; save keeps the session)
python tools/domainwatchdog_test.py session                           (uses the session saved by login ... save)
"""
import sys
from playwright.sync_api import sync_playwright
B = "http://172.21.78.227:18162"; cmd = sys.argv[1]; st = "domainwatchdog_state.json"
with sync_playwright() as p:
    b = p.chromium.launch()
    if cmd == "anon":
        r = p.request.new_context()
        for path in ["/api/config", "/api/me", "/api/watchlists", "/api/domains/wikipedia.org", "/content/home.md"]:
            x = r.get(B + path, headers={"Accept": "application/json"}); print("anon", path, x.status)
        x = r.post(B + "/api/register", data={"email": "someone@example.com", "password": "Abcdefgh1234!xyz"})
        print("anon register", x.status, x.json().get("detail"))
        x = r.post(B + "/api/login", data={"email": "admin@domainwatchdog.lan", "password": "wrong-password-123"})
        print("anon login with a wrong password", x.status)
    elif cmd == "login":
        c = b.new_context(locale="en-US"); pg = c.new_page()
        pg.goto(B + "/#/login", wait_until="networkidle")
        pg.get_by_label("Email address").fill(sys.argv[2]); pg.get_by_label("Password").fill(sys.argv[3])
        pg.get_by_role("button", name="Submit").click(); pg.wait_for_timeout(2500)
        me = c.request.get(B + "/api/me", headers={"Accept": "application/json"})
        ok = me.status == 200
        print("login", sys.argv[2], "OK" if ok else "FAILED", me.status, [k["name"] + (" (Secure)" if k["secure"] else "") for k in c.cookies()])
        if ok and len(sys.argv) > 4: c.storage_state(path=st)
    elif cmd == "session":
        c = b.new_context(storage_state=st, locale="en-US")
        me = c.request.get(B + "/api/me", headers={"Accept": "application/json"})
        wl = c.request.get(B + "/api/watchlists", headers={"Accept": "application/json"})
        print("saved session:", me.status, me.text()[:80], "| watchlists", wl.status, len(wl.json()) if wl.ok else "")
    b.close()
