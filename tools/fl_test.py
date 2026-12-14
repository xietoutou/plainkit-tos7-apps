"""Flarum UI test. Usage: fl_test.py <outdir> <step> [args]   env: URL (default http://172.21.78.227:18154)
steps: login U P | post U P | signup NAME EMAIL PW | admin U P | shots U P
"""
import os, sys, time
from playwright.sync_api import sync_playwright

out, step = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
B = os.environ.get("URL", "http://172.21.78.227:18154")
os.makedirs(out, exist_ok=True)


def dump(pg, name, n=70):
    time.sleep(1.5)
    print("url:", pg.url, "title:", pg.title())
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:n])
    pg.screenshot(path=os.path.join(out, name + ".png"))


def login(pg, u, p):
    pg.goto(B + "/")
    pg.wait_for_selector(".item-logIn button, .SessionDropdown", timeout=30000)
    if pg.locator(".SessionDropdown").count():
        return True
    pg.locator(".item-logIn button").click()
    pg.wait_for_selector("input[name=identification]")
    pg.fill("input[name=identification]", u)
    pg.fill("input[name=password]", p)
    pg.keyboard.press("Enter")
    for _ in range(20):
        time.sleep(0.5)
        if pg.locator(".SessionDropdown").count():
            print("LOGIN OK", u)
            return True
        al = pg.locator(".Alert, .Modal-alert")
        if al.count() and al.first.inner_text().strip():
            print("LOGIN ALERT:", al.first.inner_text().strip()[:200])
    print("LOGIN FAILED", u)
    return False


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 1400, "height": 900}, locale="en-US", timezone_id="UTC")
    pg = ctx.new_page()
    errs, ext = [], set()
    pg.on("request", lambda r: ext.add(r.url[:100]) if not r.url.startswith(B) and r.url.startswith("http") else None)
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
    pg.on("response", lambda r: print("HTTP", r.status, r.request.method, r.url[:140]) if r.status >= 400 else None)

    if step == "shots2":
        pass
    elif step == "login":
        ok = login(pg, args[0], args[1])
        dump(pg, "login")
    elif step == "post":
        login(pg, args[0], args[1])
        pg.locator(".IndexPage-newDiscussion").click()
        pg.wait_for_selector(".ComposerBody input, .DiscussionComposer input")
        pg.locator(".Composer input.FormControl").first.fill(os.environ.get("TITLE", "Welcome to our family forum"))
        pg.locator(".Composer textarea").first.fill(os.environ.get("BODY", "This is the first **discussion**.\n\n- Markdown works\n- So do lists :smile:"))
        pg.locator(".Composer button.Button--primary").first.click()
        time.sleep(2)
        if pg.locator(".TagDiscussionModal").count():
            print("tag modal")
            pg.locator(".TagDiscussionModal .TagSelectionModal-list li, .TagDiscussionModal li").first.click()
            time.sleep(0.5)
            pg.locator(".TagDiscussionModal button[type=submit]").click()
        for _ in range(20):
            time.sleep(0.5)
            if "/d/" in pg.url:
                break
        print("discussion url:", pg.url)
        time.sleep(2)
        # reply
        pg.locator(".item-reply button, .DiscussionPage-nav .SplitDropdown-button").first.click()
        pg.wait_for_selector(".Composer textarea")
        pg.locator(".Composer textarea").first.fill(os.environ.get("REPLY", "A reply from the administrator."))
        pg.locator(".Composer button.Button--primary").first.click()
        time.sleep(3)
        dump(pg, "post")
    elif step == "signup":
        pg.goto(B + "/")
        pg.wait_for_selector(".item-signUp button", timeout=30000)
        pg.locator(".item-signUp button").click()
        pg.wait_for_selector("input[name=username]")
        pg.fill("input[name=username]", args[0])
        pg.fill("input[name=email]", args[1])
        pg.fill("input[name=password]", args[2])
        pg.keyboard.press("Enter")
        time.sleep(4)
        dump(pg, "signup")
    elif step == "activate":
        login(pg, args[0], args[1])
        pg.goto(B + "/u/" + args[2])
        time.sleep(3)
        print(pg.eval_on_selector_all("button", "e => e.filter(x => x.offsetParent !== null).map(x => [x.className.slice(0,60), (x.innerText||x.getAttribute('aria-label')||x.title||'').trim().slice(0,30)])"))
        pg.screenshot(path=os.path.join(out, "profile.png"))
        pg.get_by_text("Controls", exact=True).click(force=True)
        time.sleep(1)
        print(pg.eval_on_selector_all(".Dropdown-menu button, .Dropdown-menu a", "e => e.filter(x => x.offsetParent !== null).map(x => [x.className, x.innerText.trim()])"))
        pg.locator(".Dropdown-menu .item-edit button:visible, .Dropdown-menu button:visible:has-text('Edit')").first.click()
        pg.wait_for_selector(".EditUserModal")
        time.sleep(1)
        print("modal:", pg.locator(".EditUserModal").inner_text()[:600])
        pg.get_by_role("button", name="Activate").click()
        time.sleep(2)
        pg.locator(".EditUserModal button[type=submit]").click()
        time.sleep(3)
        dump(pg, "activate", 30)
    elif step == "page":
        login(pg, args[0], args[1])
        pg.goto(B + args[2])
        time.sleep(4)
        dump(pg, args[3] if len(args) > 3 else "page")
    print("errors:", errs[:10])
    print("external:", sorted(ext)[:20])
    br.close()


def shots(u, p, outdir):
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={"width": 1400, "height": 900}, locale="en-US", timezone_id="UTC", color_scheme="light")
        pg = ctx.new_page()
        login(pg, u, p)
        pg.goto(B + "/")
        time.sleep(4)
        pg.mouse.move(5, 890)
        pg.screenshot(path=os.path.join(outdir, "01-home.png"))
        pg.get_by_text("Grandma's dumpling recipe").first.click()
        time.sleep(4)
        pg.mouse.move(5, 890)
        pg.screenshot(path=os.path.join(outdir, "02-discussion.png"))
        pg.goto(B + "/admin")
        time.sleep(5)
        pg.mouse.move(5, 890)
        pg.screenshot(path=os.path.join(outdir, "03-admin.png"))
        br.close()


if step == "shots2":
    shots(args[0], args[1], out)
