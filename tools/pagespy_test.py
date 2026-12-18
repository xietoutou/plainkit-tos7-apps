"""PageSpy package checks against a running install (pass the password from login/admin-password.txt).

python pagespy_test.py api <base> <password>            -> protected routes refuse anonymous calls, sign-in works
python pagespy_test.py ui <base> <password> [shots_dir] -> a test page loads the SDK from <base>, the debugger signs
                                                           in, joins its room and reads console, network, page and
                                                           storage; prints every request to another site
The test page is served from 127.0.0.1:18996 (another origin than PageSpy, as in real use).
"""
import functools, http.server, json, sys, tempfile, threading, time, urllib.error, urllib.request
from pathlib import Path

DEMO = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Checkout test page</title>
<script crossorigin="anonymous" src="BASE/page-spy/index.min.js"></script>
<script>window.$pageSpy = new PageSpy({ project: 'demo-shop', title: 'Checkout test page' });</script>
<style>body{font-family:sans-serif;margin:40px} button{padding:8px 16px}</style></head>
<body><h1>Checkout</h1><p>Test page for the remote debugger.</p><button id="pay">Pay now</button>
<script>
localStorage.setItem('cart', JSON.stringify({ items: 2, total: 39.8 }));
sessionStorage.setItem('step', 'checkout');
console.log('Checkout page loaded', { items: 2, total: 39.8 });
console.info('Using test payment provider');
console.warn('Coupon SAVE10 has expired');
fetch('/cart.json').then(r => r.json()).then(d => console.log('Cart from server', d));
document.getElementById('pay').onclick = () => {
  fetch('/pay', { method: 'POST', body: JSON.stringify({ amount: 39.8 }) });
  console.error('Payment failed: card declined (test)');
};
</script></body></html>
"""
CART = {"items": [{"sku": "TEA-01", "name": "Green tea", "qty": 1, "price": 19.9},
                  {"sku": "MUG-02", "name": "Mug", "qty": 1, "price": 19.9}], "total": 39.8}


def call(method, url, body=None, token=None):
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def api(base, pw):
    for path in ["/api/v1/room/list", "/api/v1/log/list?page=1&size=10", "/api/v1/logGroup/list?page=1&size=10",
                 "/api/v1/auth/status"]:
        print(f"anon GET {path} -> {call('GET', base + path)[0]}")
    st, txt = call("POST", base + "/api/v1/auth/verify", {"password": pw + "x"})
    print("wrong password ->", st, json.loads(txt)["code"])
    st, txt = call("POST", base + "/api/v1/auth/verify", {"password": pw})
    tok = json.loads(txt)["data"]["token"]
    print("right password ->", st, "token expires in", json.loads(txt)["data"]["expiresIn"], "s")
    print("room list with token ->", call("GET", base + "/api/v1/room/list", token=tok)[0])
    print("room list with a changed token ->", call("GET", base + "/api/v1/room/list", token=tok[:-2] + "xx")[0])


def ui(base, pw, shots):
    from playwright.sync_api import sync_playwright
    site = Path(tempfile.mkdtemp())
    (site / "demo.html").write_text(DEMO.replace("BASE", base), encoding="utf-8")
    (site / "cart.json").write_text(json.dumps(CART), encoding="utf-8")

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            self.send_response(402)
            self.end_headers()

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 18996), functools.partial(Quiet, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    ext = {}

    def watch(ctx, who):
        ctx.on("request", lambda r: r.url.startswith(("http:", "https:", "ws:")) and not r.url.startswith(
            (base, "http://127.0.0.1:18996")) and ext.setdefault(r.url[:100], who))

    def shot(pg, name):
        if shots:
            Path(shots).mkdir(parents=True, exist_ok=True)
            pg.screenshot(path=f"{shots}/{name}.png")

    def lines(pg):
        return [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]

    with sync_playwright() as p:
        b = p.chromium.launch()
        c1 = b.new_context(viewport={"width": 1280, "height": 800}, locale="en-US")
        watch(c1, "test page")
        demo = c1.new_page()
        demo.goto("http://127.0.0.1:18996/demo.html", wait_until="load")
        time.sleep(4)
        c2 = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
        watch(c2, "debugger")
        pg = c2.new_page()
        pg.goto(base + "/#/room-list", wait_until="load")
        pg.wait_for_selector("input[type=password]")
        time.sleep(2)
        shot(pg, "01-sign-in")
        pg.fill("input[type=password]", pw + "x")
        pg.click("button:has-text('Login')")
        time.sleep(2)
        print("wrong password, still on the sign-in form:", pg.locator("input[type=password]").count() == 1)
        pg.fill("input[type=password]", pw)
        pg.click("button:has-text('Login')")
        pg.wait_for_selector("button:has-text('Debug')")
        time.sleep(2)
        print("rooms:", [l for l in lines(pg) if "Checkout" in l or "demo-shop" in l])
        shot(pg, "02-connections")
        with c2.expect_page() as newp:
            pg.click("button:has-text('Debug')")
        dbg = newp.value
        dbg.wait_for_load_state()
        time.sleep(5)
        demo.click("#pay")
        time.sleep(3)
        print("console:", [l for l in lines(dbg) if any(k in l for k in ("Checkout", "Coupon", "Cart", "Payment"))])
        shot(dbg, "03-console")
        for tab, name in [("Network", "04-network"), ("Page", "05-page"), ("Storage", "06-storage"),
                          ("System", None)]:
            dbg.locator(".ant-menu-item").filter(has_text=tab).first.click()
            time.sleep(2)
            t = lines(dbg)
            if tab == "Network":
                print("network:", [l for l in t if l in ("/cart.json", "/pay", "/api/v1/room/create", "402")])
            elif tab == "Page":
                print("page:", [l for l in t if "demo.html" in l])
            elif tab == "Storage":
                print("storage:", [l for l in t if "cart" in l])
            else:
                print("system:", [l for l in t if "Chrome/" in l][:1])
            if name:
                shot(dbg, name)
        dbg.locator(".ant-menu-item").filter(has_text="Console").first.click()
        time.sleep(1)
        ed = dbg.locator(".cm-content:visible, [contenteditable=true]:visible, textarea:visible")
        (ed.last if ed.count() else dbg.get_by_text("Executable code")).click()
        dbg.keyboard.type("document.title")
        dbg.click("button:has-text('Run')")
        time.sleep(2)
        print("run code in the page:", [l for l in lines(dbg) if l == "Checkout test page"][:1])
        b.close()
    srv.shutdown()
    print("requests to other sites:", json.dumps(ext, indent=1) if ext else "none")


if __name__ == "__main__":
    cmd, base, pw = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
    if cmd == "api":
        api(base, pw)
    else:
        ui(base, pw, sys.argv[4] if len(sys.argv) > 4 else None)
