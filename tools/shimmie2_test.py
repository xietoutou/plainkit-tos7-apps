"""Browser checks for the PlainKit Shimmie2 package (Playwright) against a test install.

python tools/shimmie2_test.py anon
python tools/shimmie2_test.py login <user> <password> [save]
python tools/shimmie2_test.py session   (uses the session saved by login ... save)
"""
import sys
from playwright.sync_api import sync_playwright
B="http://172.21.78.227:18161"; cmd=sys.argv[1]; st="shimmie2_state.json"
with sync_playwright() as p:
    b=p.chromium.launch()
    if cmd=="login":
        c=b.new_context(); pg=c.new_page()
        pg.goto(B+"/user_admin/login"); pg.fill("input[name=user]",sys.argv[2]); pg.fill("input[name=pass]",sys.argv[3]); pg.click("form input[type=submit]"); pg.wait_for_load_state('networkidle')
        t=pg.locator("body").inner_text(); ok="Logged in as" in t
        print("login", sys.argv[2], "OK" if ok else "FAILED")
        if ok and len(sys.argv)>4: c.storage_state(path=st)
    elif cmd=="session":
        c=b.new_context(storage_state=st); pg=c.new_page(); pg.goto(B+"/setup"); pg.wait_for_load_state('networkidle')
        t=pg.locator("body").inner_text(); print("saved session:", "logged in, board config" if "Logged in as" in t and "Board Config" in pg.title()+t else "NOT logged in ("+pg.title()+")")
    elif cmd=="anon":
        c=b.new_context(); pg=c.new_page()
        for path in ["/post/list","/post/view/1","/upload","/user_admin/create","/setup"]:
            r=pg.goto(B+path); print("anon", path, r.status, pg.title())
    b.close()
