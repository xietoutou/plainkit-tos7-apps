"""DVinyl UI test. Usage: dvinyl_test.py <step> <outdir> <token_file> [arg]
Steps: setup_bad | setup | login | look <path> | ...
Base URL: DV_URL (default http://172.21.78.227:18110). Admin session in <outdir>/state.json.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

step, out, tokfile = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ.get("DV_URL", "http://172.21.78.227:18110")
TOKEN = open(tokfile, encoding="utf-8").read().strip()
ADMIN_PW = "Vinyl-Shelf-2026"
os.makedirs(out, exist_ok=True)
ST = os.path.join(out, "state.json")


def dump(pg, name):
    time.sleep(2)
    print("url:", pg.url)
    print("inputs:", pg.eval_on_selector_all("input,select,textarea",
          "e => e.filter(x => x.type !== 'hidden').map(x => [x.tagName, x.name, x.id, x.type, x.placeholder].join('|'))"))
    print("buttons:", [t.strip() for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:30])
    print("links:", [t.strip() + "->" + (a or "") for t, a in zip(pg.locator("a:visible").all_inner_texts(),
          pg.eval_on_selector_all("a:visible", "e => e.map(x => x.getAttribute('href'))")) if t.strip()][:40])
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:60])
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=False)


def fill_setup(pg, token):
    pg.goto(B + "/setup", wait_until="networkidle")
    pg.fill("#setupToken", token)
    pg.fill("input[name=username]", "admin")
    pg.fill("input[name=email]", "admin@homelab.example")
    pg.fill("#password", ADMIN_PW)
    pg.fill("#confirmPassword", ADMIN_PW)
    pg.get_by_role("button", name="Complete Installation").click()
    pg.wait_for_load_state("networkidle"); time.sleep(2)


with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []

    def ctx(state=None):
        return b.new_context(viewport={"width": 1366, "height": 860}, locale="en-US",
                             storage_state=state if state and os.path.exists(state) else None)

    if step == "setup_bad":
        c = ctx(); pg = c.new_page()
        fill_setup(pg, "wrong-token-123")
        dump(pg, "setup_bad")

    elif step == "setup":
        c = ctx(); pg = c.new_page()
        fill_setup(pg, TOKEN)
        dump(pg, "after_setup")
        c.storage_state(path=ST)

    elif step == "login":
        c = ctx(); pg = c.new_page()
        pg.goto(B + "/login", wait_until="networkidle")
        dump(pg, "login_page")
        user_sel = "input[name=username], input[name=email], input[name=identifier]"
        pg.locator(user_sel).first.fill("admin")
        pg.fill("input[type=password]", arg or ADMIN_PW)
        pg.locator("button[type=submit], input[type=submit]").first.click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        dump(pg, "after_login")
        if not arg:
            c.storage_state(path=ST)

    elif step == "item":
        # arg: path to a cover image
        c = ctx(ST); pg = c.new_page()
        pg.goto(B + "/add-music/manual", wait_until="networkidle")
        pg.fill("input[name=title]", "Night Market Sessions")
        pg.fill("input[name=artist]", "The Lamplighters")
        pg.fill("input[name=year]", "1987")
        pg.locator("input[name=media_type]").first.check()
        pg.fill("input[name=label]", "Harbour Records")
        pg.fill("input[name=genres]", "Jazz")
        pg.set_input_files("#fileInputImages", arg)
        time.sleep(2)
        pg.fill("textarea[name=comments]", "First pressing, found at a weekend market")
        for h in pg.eval_on_selector_all("button", "e => e.filter(x => x.innerText.includes('Collection')).map(x => x.outerHTML.slice(0, 220))"):
            print("BTN", h)
        btn = pg.locator("button[type=submit]:visible").filter(has_text="Collection")
        if not btn.count():
            btn = pg.locator("button:visible").filter(has_text="Collection")
        btn.last.click()
        pg.wait_for_load_state("networkidle"); time.sleep(3)
        dump(pg, "after_item")

    elif step == "books":
        # turn on the Books module, then search Open Library (no API key needed)
        c = ctx(ST); pg = c.new_page()
        pg.goto(B + "/admin", wait_until="networkidle")
        box = pg.locator("input[name=booksActive]")
        if not box.is_checked():
            box.evaluate("e => e.click()")
            time.sleep(1)
            pg.get_by_role("button", name="SAVE PREFERENCES").click()
            pg.wait_for_load_state("networkidle"); time.sleep(2)
        pg.goto(B + "/add-books", wait_until="networkidle")
        dump(pg, "add_books")
        q = pg.locator("input[name=query]")
        q.fill(arg or "The Hobbit")
        q.press("Enter")
        pg.wait_for_load_state("networkidle"); time.sleep(6)
        dump(pg, "books_results")

    elif step == "invite":
        c = ctx(ST); pg = c.new_page()
        pg.goto(B + "/admin", wait_until="networkidle")
        pg.eval_on_selector("form[action*='invite-links/create']", "f => { f.querySelector('select[name=role]').value = 'editor'; f.requestSubmit(); }")
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        links = pg.eval_on_selector_all("input, a, code, span, p, div", "e => e.map(x => x.value || x.getAttribute('href') || '').filter(v => v.includes('/join/'))")
        if not links:
            import re
            links = re.findall(r"https?://[^\s\"'<]+/join/[A-Za-z0-9_-]+", pg.content())
        print("LINKS", [l[:60] for l in links[:3]])
        open(os.path.join(out, "invite.txt"), "w").write(links[0] if links[0].startswith("http") else B + links[0])
        pg.evaluate("() => { const p = document.querySelector('[data-tab-panel=members]'); document.querySelectorAll('[data-tab-panel]').forEach(x => x.classList.add('hidden')); if (p) { p.classList.remove('hidden'); p.scrollIntoView(); } }")
        time.sleep(1)
        dump(pg, "members_link")

    elif step == "join":
        link = open(os.path.join(out, "invite.txt")).read().strip()
        c = ctx(); pg = c.new_page()
        pg.goto(link, wait_until="networkidle")
        dump(pg, "join_page")
        pg.fill("input[name=username]", "mali")
        pg.fill("input[name=email]", "mali@homelab.example")
        pg.fill("input[name=password]", "Mali-Records-2026")
        pg.fill("input[name=password_confirm]", "Mali-Records-2026")
        pg.locator("button[type=submit]").first.click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        dump(pg, "join_after")
        pg.goto(B + "/collection?type=music", wait_until="networkidle")
        dump(pg, "member_collection")

    elif step == "look":
        c = ctx(ST); pg = c.new_page()
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:160]))
        pg.goto(B + arg, wait_until="networkidle")
        dump(pg, "look_" + (arg.strip("/").replace("/", "_").replace("?", "_") or "root"))
        print("errors:", errs[:6])

    b.close()
