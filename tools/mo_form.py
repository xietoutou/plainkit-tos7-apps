"""mosparo form test: serves a fake website http://172.21.78.227:18199/ with a contact form protected by mosparo,
fills it, ticks the mosparo box, submits, and writes the posted fields to <out>/post.json.
Usage: mo_form.py <out> <keys.json> <name> <email> <message> <shot|-> <webroot served on 18199>
"""
import json, os, sys, time
from urllib.parse import parse_qsl
from playwright.sync_api import sync_playwright

out, keys, name, email, msg = sys.argv[1:6]
shot = sys.argv[6] if sys.argv[6] != "-" else ""
host, uuid, pub, _priv = json.load(open(keys))
os.makedirs(out, exist_ok=True)
PAGE = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Rosemary Bakery - Contact</title>
<style>body{{font-family:Georgia,serif;background:#fbf7f0;color:#3b2f2a;max-width:560px;margin:40px auto}}
label{{display:block;margin-top:14px}}input,textarea{{width:100%;padding:8px;font-size:15px;box-sizing:border-box}}
button{{margin-top:16px;padding:10px 22px;background:#8a5a2b;color:#fff;border:0;font-size:15px}}</style></head>
<body><h1>Rosemary Bakery</h1><p>Questions about a cake order? Write to us.</p>
<form id="contact" method="post" action="http://172.21.78.227:18199/submit">
<label>Name<input name="name"></label><label>Email<input name="email" type="email"></label>
<label>Message<textarea name="message" rows="4"></textarea></label>
<div id="mosparo-box"></div><button type="submit">Send message</button></form>
<script src="{host}/build/mosparo-frontend.js"></script>
<script>window.m = new mosparo('mosparo-box', '{host}', '{uuid}', '{pub}', {{loadCssResource: true}});</script>
</body></html>"""

with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": 1366, "height": 860}, locale="en-US")
    errs, posted = [], {}
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
    pg.on("response", lambda r: print("HTTP", r.status, r.request.method, r.url[:120]) if r.status >= 400 or "/api/" in r.url else None)

    def route(rt):
        if rt.request.method == "POST":
            posted.update(parse_qsl(rt.request.post_data or "", keep_blank_values=True))
            rt.fulfill(status=200, content_type="text/html", body="<h1>Thank you</h1>")
        else:
            rt.continue_()

    open(os.path.join(sys.argv[7], "contact.html"), "w", encoding="utf-8").write(PAGE)
    pg.route("http://172.21.78.227:18199/**", route)
    pg.goto("http://172.21.78.227:18199/contact.html")
    time.sleep(4)
    print("box html:", pg.locator("#mosparo-box").inner_html()[:300])
    print("early errors:", errs[:8])
    pg.fill("input[name=name]", name)
    pg.fill("input[name=email]", email)
    pg.fill("textarea[name=message]", msg)
    pg.locator("#mosparo-box .mosparo__checkbox").first.click()
    time.sleep(8)
    print("box:", pg.locator("#mosparo-box").inner_text().replace("\n", " | ")[:200])
    print("box class:", pg.locator("#mosparo-box > div").first.get_attribute("class"))
    if shot:
        pg.screenshot(path=os.path.join(out, shot + ".png"))
    pg.click("button[type=submit]")
    time.sleep(3)
    print("after submit:", pg.url, pg.locator("body").inner_text()[:80].replace("\n", " | "))
    print("posted keys:", sorted(posted))
    json.dump(posted, open(os.path.join(out, "post.json"), "w"))
    print("isSecureContext:", pg.evaluate("window.isSecureContext"))
    print("errors:", errs[:8])
    br.close()
