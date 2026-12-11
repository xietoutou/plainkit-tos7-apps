"""Wishlist UI test. Usage: wishlist_test.py <step> <outdir> <password_file> [arg]
Steps: login | look <path> | signup_blocked | item | invite | guest | claim
Base URL: WL_URL (default http://172.21.78.227:18109). Admin session in <outdir>/state.json, guest in guest.json.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
B = os.environ.get("WL_URL", "http://172.21.78.227:18109")
PW = open(pwfile, encoding="utf-8").read().strip()
os.makedirs(out, exist_ok=True)
ST, GST = os.path.join(out, "state.json"), os.path.join(out, "guest.json")
GUEST_PW = "Nok-Gift-List-2026"


def dump(pg, name):
    time.sleep(2)
    print("url:", pg.url)
    print("inputs:", pg.eval_on_selector_all("input,select,textarea",
          "e => e.filter(x => x.type !== 'hidden').map(x => [x.tagName, x.name, x.id, x.type, x.placeholder].join('|'))"))
    print("buttons:", [t.strip() for t in pg.locator("button:visible").all_inner_texts() if t.strip()][:30])
    print("links:", [t.strip() + "->" + (a or "") for t, a in zip(pg.locator("a:visible").all_inner_texts(),
          pg.eval_on_selector_all("a:visible", "e => e.map(x => x.getAttribute('href'))")) if t.strip()][:30])
    txt = [l.strip() for l in pg.locator("body").inner_text().split("\n") if l.strip()]
    print("text:", txt[:50])
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=True)


with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []

    def ctx_for(state):
        c = b.new_context(viewport={"width": 1366, "height": 860}, locale="en-US",
                          storage_state=state if state and os.path.exists(state) else None)
        return c

    if step == "login":
        c = ctx_for(None); pg = c.new_page()
        pg.goto(B + "/", wait_until="networkidle")
        dump(pg, "login_page")
        pg.fill("input[name=username]", "admin")
        pg.fill("input[name=password]", "wrong-password-123")
        pg.get_by_role("button", name="Sign in").click(); time.sleep(2)
        print("WRONG:", [l for l in pg.locator("body").inner_text().split("\n") if "ncorrect" in l or "nvalid" in l][:3], pg.url)
        pg.goto(B + "/login", wait_until="networkidle")
        pg.fill("input[name=username]", "admin")
        pg.fill("input[name=password]", PW)
        pg.get_by_role("button", name="Sign in").click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        dump(pg, "after_login")
        c.storage_state(path=ST)

    elif step == "look":
        c = ctx_for(GST if os.environ.get("AS_GUEST") else ST); pg = c.new_page()
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:160]))
        pg.goto(B + arg, wait_until="networkidle")
        dump(pg, "look_" + (arg.strip("/").replace("/", "_") or "root"))
        print("errors:", errs[:6])

    elif step == "item":
        c = ctx_for(ST); pg = c.new_page()
        pg.goto(B + "/lists/" + arg + "/create-item", wait_until="networkidle")
        pg.fill("input[name=name]", "Wireless headphones")
        pg.fill("input[name=formatted-price]", "59.99")
        pg.fill("textarea[name=note]", "Over-ear, **black** please")
        pg.check("input[name=mostWanted]")
        pg.get_by_role("button", name="Create item", exact=True).click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        pg.goto(B + "/lists/" + arg + "/create-item", wait_until="networkidle")
        pg.fill("input[name=name]", "Hiking backpack 30L")
        pg.fill("input[name=formatted-price]", "85")
        pg.get_by_role("button", name="Create item", exact=True).click()
        pg.wait_for_load_state("networkidle"); time.sleep(2)
        pg.goto(B + "/lists/" + arg, wait_until="networkidle")
        dump(pg, "owner_list")

    elif step == "invite":
        c = ctx_for(ST); pg = c.new_page()
        pg.goto(B + "/admin/users", wait_until="networkidle")
        pg.get_by_role("button", name="Invite User").click(); time.sleep(2)
        dump(pg, "invite_modal")
        if arg == "go":
            pg.locator("[role=dialog] [role=option]").filter(has_text="Default").first.click(); time.sleep(1)
            with pg.expect_response(lambda r: "/api/users/invite" in r.url) as ri:
                pg.get_by_role("button", name="Invite", exact=True).click()
            resp = ri.value
            print("API", resp.status)
            time.sleep(2)
            dump(pg, "invite_link")
            link = resp.json()["url"]
            open(os.path.join(out, "invite.txt"), "w").write(link)
            print("INVITE", link[:60] + "...")

    elif step == "guest":
        link = open(os.path.join(out, "invite.txt")).read().strip()
        c = ctx_for(None); pg = c.new_page()
        pg.goto(link, wait_until="networkidle")
        dump(pg, "guest_signup")
        pg.fill("input[name=name]", "Nok")
        pg.fill("input[name=username]", "nok")
        pg.fill("input[name=email]", "nok@homelab.example")
        pg.fill("input[name=password]", GUEST_PW)
        pg.fill("#confirmpassword", GUEST_PW)
        pg.get_by_role("button", name="Create account").click()
        pg.wait_for_load_state("networkidle"); time.sleep(3)
        dump(pg, "guest_home")
        c.storage_state(path=GST)

    elif step == "claim":
        c = ctx_for(GST); pg = c.new_page()
        pg.goto(B + "/lists/" + arg, wait_until="networkidle")
        dump(pg, "guest_list_before")
        if pg.get_by_role("button", name="Unclaim").count() == 0:
            pg.get_by_role("button", name="Claim").first.click(); time.sleep(3)
        pg.goto(B + "/lists/" + arg, wait_until="networkidle")
        dump(pg, "guest_list_after")
        pg.goto(B + "/claims", wait_until="networkidle")
        dump(pg, "guest_claims")

    elif step == "live":
        # guest watches the admin's list while the admin adds an item with an uploaded image
        lid, img = arg.split(",")[:2]
        ITEM = arg.split(",")[2] if arg.count(",") > 1 else "Desk lamp"
        gc = ctx_for(GST); gp = gc.new_page()
        gp.goto(B + "/lists/" + lid, wait_until="networkidle"); time.sleep(2)
        print("GUEST BEFORE has lamp:", ITEM in gp.locator("body").inner_text())
        ac = ctx_for(ST); ap = ac.new_page()
        ap.goto(B + "/lists/" + lid + "/create-item", wait_until="networkidle")
        ap.fill("input[name=name]", ITEM)
        ap.fill("input[name=formatted-price]", "24.50")
        ap.set_input_files("input[name=image]", img)
        time.sleep(1)
        ap.get_by_role("button", name="Create item", exact=True).click()
        ap.wait_for_load_state("networkidle")
        for i in range(15):
            time.sleep(1)
            if ITEM in gp.locator("body").inner_text():
                print("GUEST LIVE: lamp appeared after", i + 1, "s without reload")
                break
        else:
            print("GUEST LIVE: not seen")
        time.sleep(2)
        srcs = gp.eval_on_selector_all("img", "e => e.map(x => [x.getAttribute('src'), x.naturalWidth])")
        print("IMGS:", [s for s in srcs if s[0] and "assets" in s[0]])
        dump(gp, "guest_live")

    elif step == "signup_blocked":
        c = ctx_for(None); pg = c.new_page()
        r = pg.goto(B + "/signup", wait_until="networkidle")
        print("SIGNUP status", r.status)
        dump(pg, "signup_blocked")

    b.close()
