"""Checks for the PlainKit OxiCloud package against a test install (Playwright and its HTTP client).

python tools/oxicloud_test.py anon
python tools/oxicloud_test.py login <user> <password>     (browser login, upload, folder, share link)
python tools/oxicloud_test.py dav <user> <password>       (WebDAV with the account password)
python tools/oxicloud_test.py user <admin> <password>     (admin creates user "alice", alice logs in, sees no admin API)
python tools/oxicloud_test.py copy <user> <password>      (copy-link button over plain HTTP, file "Rental agreement.pdf" in Documents)
"""
import re, sys
from playwright.sync_api import sync_playwright
B = "http://172.21.78.227:18163"; cmd = sys.argv[1]
with sync_playwright() as p:
    if cmd == "anon":
        r = p.request.new_context()
        for path in ["/api/auth/me", "/api/files", "/webdav/", "/caldav/", "/carddav/"]:
            x = r.fetch(B + path, method="PROPFIND" if "dav" in path else "GET"); print("anon", path, x.status)
        x = r.post(B + "/api/setup", data={"username": "intruder", "email": "x@example.com", "password": "Abcdefgh1234!xyz"})
        print("anon setup", x.status, x.text()[:90])
        x = r.post(B + "/api/auth/register", data={"username": "someone", "email": "someone@example.com", "password": "Abcdefgh1234!xyz"})
        print("anon register", x.status, x.text()[:90])
        x = r.post(B + "/api/auth/login", data={"username": "admin", "password": "wrong-password-123"})
        print("anon login with a wrong password", x.status)
    elif cmd == "dav":
        r = p.request.new_context(http_credentials={"username": sys.argv[2], "password": sys.argv[3], "send": "always"})
        x = r.fetch(B + "/webdav/", method="PROPFIND", headers={"Depth": "1"}); print("dav PROPFIND", x.status)
        x = r.put(B + "/webdav/dav-test.txt", data="hello from WebDAV\n"); print("dav PUT", x.status)
        x = r.get(B + "/webdav/dav-test.txt"); print("dav GET", x.status, repr(x.text()[:40]))
        x = r.fetch(B + "/caldav/", method="PROPFIND", headers={"Depth": "0"}); print("caldav PROPFIND", x.status)
        x = r.fetch(B + "/carddav/", method="PROPFIND", headers={"Depth": "0"}); print("carddav PROPFIND", x.status)
    elif cmd == "user":
        b = p.chromium.launch(); c = b.new_context(); pg = c.new_page()
        pg.goto(B + "/login"); pg.wait_for_timeout(1500)
        pg.fill("#login-username", sys.argv[2]); pg.fill("#login-password", sys.argv[3]); pg.click("button[type=submit]"); pg.wait_for_timeout(3000)
        h = {"X-CSRF-Token": next(k["value"] for k in c.cookies() if k["name"] == "oxicloud_csrf")}
        x = c.request.post(B + "/api/admin/users", data={"username": "alice", "password": "Alice-Test-Pass-2027", "email": "alice@example.com"}, headers=h)
        print("create alice", x.status, x.text()[:80])
        c2 = b.new_context(); pg2 = c2.new_page(); pg2.goto(B + "/login"); pg2.wait_for_timeout(1500)
        pg2.fill("#login-username", "alice"); pg2.fill("#login-password", "Alice-Test-Pass-2027"); pg2.click("button[type=submit]"); pg2.wait_for_timeout(3000)
        me = c2.request.get(B + "/api/auth/me"); print("alice login", me.status, me.json().get("role") if me.ok else "")
        print("alice /api/admin/users", c2.request.get(B + "/api/admin/users").status)
        b.close()
    elif cmd == "copy":
        b = p.chromium.launch(); c = b.new_context(locale="en-US", viewport={"width": 1400, "height": 860}); pg = c.new_page()
        prompts = []; pg.on("dialog", lambda d: (prompts.append(d.default_value), d.dismiss()))
        pg.goto(B + "/login"); pg.wait_for_timeout(1500)
        pg.fill("#login-username", sys.argv[2]); pg.fill("#login-password", sys.argv[3]); pg.click("button[type=submit]"); pg.wait_for_timeout(3000)
        print("secure context:", pg.evaluate("window.isSecureContext"), "| clipboard helper:", pg.evaluate("typeof navigator.clipboard && typeof navigator.clipboard.writeText"))
        pg.evaluate("""() => { window.__copied = []; document.addEventListener('copy', e => window.__copied.push(document.getSelection().toString()), true); }""")
        pg.get_by_text("Documents", exact=True).last.dblclick(); pg.wait_for_timeout(2500)
        pg.get_by_text("Rental agreement.pdf").first.click(button="right"); pg.wait_for_timeout(800)
        pg.get_by_text("Share", exact=True).last.click(); pg.wait_for_timeout(1500)
        pg.get_by_text(re.compile(r"^Public link")).first.click(); pg.wait_for_timeout(1200)
        dlg = pg.locator("[role=dialog]").last
        if dlg.get_by_role("button", name="Create link").count() and not dlg.locator("button[title*=opy], button[aria-label*=opy]").count():
            dlg.get_by_role("button", name="Create link").click(); pg.wait_for_timeout(2000)
        cp = dlg.locator("button[title*=opy], button[aria-label*=opy]").first
        cp.click(); pg.wait_for_timeout(1500)
        print("copied text:", pg.evaluate("window.__copied"), "| prompts:", prompts)
        print("toasts:", [t for t in pg.locator("body").inner_text().splitlines() if "opied" in t or "copy" in t.lower()][:3])
        b.close()
    elif cmd == "login":
        b = p.chromium.launch(); c = b.new_context(locale="en-US", viewport={"width": 1366, "height": 850}); pg = c.new_page()
        pg.goto(B + "/login", wait_until="load"); pg.wait_for_timeout(1500)
        pg.fill("#login-username", sys.argv[2]); pg.fill("#login-password", sys.argv[3])
        pg.click("button[type=submit]"); pg.wait_for_timeout(4000)
        me = c.request.get(B + "/api/auth/me")
        print("login", sys.argv[2], "OK" if me.status == 200 else "FAILED", me.status, pg.url.replace(B, ""),
              [k["name"] + (" (Secure)" if k["secure"] else "") for k in c.cookies()])
        if me.status == 200 and len(sys.argv) > 4:
            h = {"X-CSRF-Token": next(k["value"] for k in c.cookies() if k["name"] == "oxicloud_csrf")}
            x = c.request.post(B + "/api/auth/app-passwords", data={"label": "PlainKit test"}, headers=h)
            ap = x.json(); print("app password", x.status, sorted(ap))
            tok = next((ap[k] for k in ("password", "token", "plain_password") if k in ap), None)
            import re; print("DAV help mentions", sorted(set(re.findall(r"https?://[^/\s'\"]+", str(ap.get("instructions", ""))))))
            r = p.request.new_context(http_credentials={"username": sys.argv[2], "password": tok or "", "send": "always"})
            x = r.fetch(B + "/webdav/", method="PROPFIND", headers={"Depth": "1"}); print("dav PROPFIND", x.status)
            x = r.put(B + "/webdav/dav-test.txt", data="hello from WebDAV\n"); print("dav PUT", x.status)
            x = r.get(B + "/webdav/dav-test.txt"); print("dav GET", x.status, repr(x.text()[:40]))
            x = r.fetch(B + "/caldav/", method="PROPFIND", headers={"Depth": "0"}); print("caldav PROPFIND", x.status)
            x = r.fetch(B + "/carddav/", method="PROPFIND", headers={"Depth": "0"}); print("carddav PROPFIND", x.status)
            pg.goto(B + "/files", wait_until="load"); pg.wait_for_timeout(3000)
            print("dav-test.txt in the web file list:", pg.get_by_text("dav-test.txt").count() > 0)
            root = pg.url.rstrip("/").split("/")[-1]
            fl = c.request.get(B + "/api/files?folder_id=" + root).json()
            items = fl if isinstance(fl, list) else fl.get("files") or fl.get("items") or []
            f = next((i for i in items if i.get("name") == "dav-test.txt"), None)
            print("file list keys:", sorted(fl)[:8] if isinstance(fl, dict) else "list", "found:", bool(f))
            if f:
                x = c.request.post(B + "/api/shares", data={"item_id": f["id"], "item_type": "file", "item_name": "dav-test.txt"}, headers=h)
                sh = x.json(); print("share", x.status, sh.get("url"))
                if sh.get("url"):
                    y = p.request.new_context().get(B + "/api/s/" + sh["url"].rstrip("/").split("/")[-1])
                    print("anon share info", y.status)
        b.close()
