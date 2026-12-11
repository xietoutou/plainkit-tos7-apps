"""Browser test for the Weblate package.

Usage: weblate_test.py <step> <outdir> <password_file> [arg]
Base URL: WL_URL (default http://172.21.78.227:18111). Admin session in <outdir>/state.json.
"""
import os
import sys
import json
from playwright.sync_api import sync_playwright

B = os.environ.get("WL_URL", "http://172.21.78.227:18111")
step, out, pwf = sys.argv[1], sys.argv[2], sys.argv[3]
arg = sys.argv[4] if len(sys.argv) > 4 else ""
os.makedirs(out, exist_ok=True)
PW = open(pwf, encoding="utf-8").read().strip()
STATE = os.path.join(out, os.environ.get("WL_STATE", "state.json"))


def shot(pg, name, full=False):
    pg.screenshot(path=os.path.join(out, name + ".png"), full_page=full)


def mails(to):
    """Test-only: read messages from the Mailpit test mail catcher (MAILPIT env)."""
    import urllib.request, re
    M = os.environ.get("MAILPIT", "http://172.21.78.227:18925")
    lst = json.load(urllib.request.urlopen(M + "/api/v1/messages"))["messages"]
    res = []
    for m in lst:
        if any(t["Address"] == to for t in m["To"]):
            body = json.load(urllib.request.urlopen(M + "/api/v1/message/" + m["ID"]))["Text"]
            res.append((m["Subject"], body, re.findall(r"https?://\S+", body)))
    return res


def reauth(pg):
    if "/first-factor/verify/" in pg.url:
        pg.fill("form[action='/accounts/auth/first-factor/verify/'] input[name=password]", PW)
        pg.locator("form[action='/accounts/auth/first-factor/verify/'] button[type=submit]").first.click()
        pg.wait_for_load_state("networkidle")
        pg.context.storage_state(path=STATE)


def forms(pg):
    return pg.evaluate("""() => [...document.querySelectorAll('form')].map(f => ({
        action: f.getAttribute('action'), method: f.method,
        fields: [...f.elements].filter(e => e.name).map(e => e.tagName + ':' + (e.type||'') + ':' + e.name + (e.required ? '*' : ''))}))""")


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx_args = {"viewport": {"width": 1366, "height": 860}, "locale": "en-US"}
    if step not in ("login", "login_bad") and os.path.exists(STATE):
        ctx_args["storage_state"] = STATE
    ctx = br.new_context(**ctx_args)
    pg = ctx.new_page()

    if step in ("login", "login_bad"):
        pg.goto(B + "/accounts/login/", wait_until="networkidle")
        shot(pg, "login_page")
        print(json.dumps(forms(pg), indent=1))
        pg.fill("input[name=username]", "admin")
        pg.fill("input[name=password]", PW if step == "login" else "wrong-password")
        pg.locator("form:has(input[name=password]) button[type=submit], form:has(input[name=password]) input[type=submit]").first.click()
        pg.wait_for_load_state("networkidle")
        print("url", pg.url)
        shot(pg, "after_" + step)
        print(pg.locator("body").inner_text()[:600])
        if step == "login":
            ctx.storage_state(path=STATE)

    elif step == "project":
        pg.goto(B + "/create/project/", wait_until="networkidle")
        f = pg.locator("form[action='/create/project/']")
        f.locator("input[name=name]").fill("Harbour Notes")
        f.locator("input[name=web]").fill("https://example.com/")
        f.locator("textarea[name=instructions]").fill("Keep it short and friendly.")
        f.locator("button[type=submit], input[type=submit]").first.click()
        pg.wait_for_load_state("networkidle")
        print("url", pg.url)
        print(pg.locator("body").inner_text()[:800])
        print(json.dumps(forms(pg), indent=1)[:3000])
        shot(pg, "after_project", full=True)

    elif step == "links":
        pg.goto(B + arg, wait_until="networkidle")
        for a in pg.locator("a").all():
            h = a.get_attribute("href") or ""
            if "create" in h or "component" in h:
                print(h, "|", a.inner_text().strip()[:60])

    elif step == "component":
        pg.goto(B + "/create/component/?project=1", wait_until="networkidle")
        pg.get_by_text("Translate document", exact=True).first.click()
        pg.wait_for_timeout(500)
        f = pg.locator("form[action='/create/component/doc/']")
        f.locator("input[name=docfile]").set_input_files(arg)
        f.locator("input[name=name]").fill("Ferry app")
        f.locator("select[name=source_language]").select_option(label="English")
        f.locator("button[type=submit], input[type=submit]").first.click()
        pg.wait_for_load_state("networkidle")
        for i in range(4):
            print("url", pg.url)
            print(pg.locator("body").inner_text()[:600])
            fs = [x for x in forms(pg) if x["method"] == "post" and any("csrf" not in y for y in x["fields"])]
            print(json.dumps(fs, indent=1)[:1500])
            shot(pg, "component_%d" % i, full=True)
            if "/create/component" not in pg.url:
                break
            r = pg.locator("input[type=radio][name=discovery]")
            if r.count():
                print("radios", [(x.get_attribute("value"), x.evaluate("e => e.closest('label') ? e.closest('label').innerText : ''")) for x in r.all()])
                pg.locator("input[type=radio][name=discovery][value='0']").check()
            t = pg.locator("input[name=template]")
            if t.count() and t.get_attribute("type") != "hidden" and not t.input_value():
                fm = pg.locator("input[name=filemask]").input_value()
                t.fill(fm.replace("*", "en"))
                print("template", t.input_value())
            err = pg.locator(".invalid-feedback, .alert-danger, .errorlist")
            if err.count():
                print("ERRORS", err.all_inner_texts())
            btn = pg.locator("form[method=post] button[type=submit]:visible, form[method=post] input[type=submit]:visible").last
            if not btn.count():
                break
            btn.click()
            pg.wait_for_load_state("networkidle")

    elif step == "newlang":
        C = "/projects/" + arg + "/"
        pg.goto(B + "/new-lang/" + arg + "/", wait_until="networkidle")
        print(json.dumps([x for x in forms(pg) if x["method"] == "post"], indent=1)[:1200])
        pg.evaluate("""() => { const s = document.querySelector('select[name=lang]');
            if (s.tomselect) s.tomselect.setValue(['th']); else s.querySelector('option[value=th]').selected = true; }""")
        shot(pg, "newlang_form")
        with pg.expect_navigation():
            pg.evaluate("() => document.querySelector('select[name=lang]').form.requestSubmit()")
        pg.wait_for_load_state("networkidle")
        print("url", pg.url)
        print(pg.locator("body").inner_text()[:500])

    elif step == "translate":
        T = {"Welcome back!": "ยินดีต้อนรับกลับมา!",
             "Buy tickets": "ซื้อตั๋ว",
             "Ferry schedule": "ตารางเรือ",
             "Your boat is ready at pier {pier}.": "เรือของคุณพร้อมแล้วที่ท่า {pier}"}
        from urllib.parse import quote
        done = 0
        for i, (k, v) in enumerate(list(T.items())):
            pg.goto(B + "/translate/" + arg + "/th/?q=" + quote('source:="%s"' % k), wait_until="networkidle")
            ta = pg.locator("textarea[name=target_0]").first
            ta.fill(v)
            if i == len(T) - 1:
                shot(pg, "editor_before_save")
            pg.locator("button[name=save]").first.click()
            pg.wait_for_load_state("networkidle")
            done += 1
            T.pop(k)
        print("saved", done, "left", list(T))
        shot(pg, "editor_after")

    elif step == "invite":
        pg.goto(B + "/manage/users/", wait_until="networkidle")
        reauth(pg)
        f = pg.locator("form[method=post]:has(input[name=email])").first
        f.locator("input[name=email]").fill("mali@homelab.example")
        f.locator("input[name=username]").fill("mali")
        f.locator("input[name=full_name]").fill("Mali")
        opts = f.locator("select[name=group] option").all_inner_texts()
        print("groups", opts)
        f.locator("select[name=group]").select_option(label=arg or "Users")
        shot(pg, "invite_form")
        f.locator("input[type=submit][value=Add]").click()
        pg.wait_for_load_state("networkidle")
        print("url", pg.url)
        print(pg.locator("body").inner_text()[:1500])
        shot(pg, "invite_after", full=True)
        for a in pg.locator("a").all():
            h = a.get_attribute("href") or ""
            if "invit" in h:
                print("LINK", h)

    elif step == "invlink":
        pg.goto(B + "/manage/users/", wait_until="networkidle")
        reauth(pg)
        link = pg.locator("button[data-clipboard-value*='/accounts/invitation/']").first.get_attribute("data-clipboard-value")
        print("LINK", link)
        open(os.path.join(out, "invite.txt"), "w").write(link)
        shot(pg, "invite_pending", full=True)

    elif step == "accept":
        link = open(os.path.join(out, "invite.txt")).read().strip()
        c2 = br.new_context(viewport={"width": 1366, "height": 860}, locale="en-US")
        q = c2.new_page()
        q.goto(link, wait_until="networkidle")
        print("url", q.url)
        print(q.locator("body").inner_text()[:1200])
        print(json.dumps([x for x in forms(q) if x["method"] == "post"], indent=1)[:1500])
        q.screenshot(path=os.path.join(out, "accept_0.png"), full_page=True)
        f = q.locator("form[action='/accounts/register/']")
        if f.locator("input[name=email]").input_value() == "":
            f.locator("input[name=email]").fill("mali@homelab.example")
        f.locator("input[name=username]").fill("mali")
        f.locator("input[name=fullname]").fill("Mali")
        vis = [e.get_attribute("name") for e in f.locator("input:visible").all()]
        print("visible inputs", vis)
        f.locator("button[type=submit], input[type=submit]").first.click()
        q.wait_for_load_state("networkidle")
        print("url", q.url)
        print(q.locator("body").inner_text()[:500])
        q.screenshot(path=os.path.join(out, "accept_1.png"), full_page=True)
        import time
        for i in range(10):
            m = [x for x in mails("mali@homelab.example") if "invitation" not in x[0].lower()]
            if m:
                break
            time.sleep(3)
        for subj, body, links in m:
            print("MAIL", subj, links)
        link = [l for l in m[0][2] if "/accounts/" in l][0]
        q.goto(link, wait_until="networkidle")
        print("url", q.url)
        print(q.locator("body").inner_text()[:600])
        print(json.dumps([x for x in forms(q) if x["method"] == "post"], indent=1)[:800])
        q.screenshot(path=os.path.join(out, "accept_2.png"), full_page=True)
        q.get_by_role("button", name="Accept invitation").click()
        q.wait_for_load_state("networkidle")
        print("url", q.url)
        print(q.locator("body").inner_text()[:500])
        print(json.dumps([x for x in forms(q) if x["method"] == "post"], indent=1)[:800])
        q.screenshot(path=os.path.join(out, "accept_3.png"), full_page=True)
        NEWPW = "Mali-Translates-2026"
        if q.locator("input[name=new_password1]").count():
            q.fill("input[name=new_password1]", NEWPW)
            q.fill("input[name=new_password2]", NEWPW)
            q.locator("form:has(input[name=new_password1]) [type=submit]").first.click()
            q.wait_for_load_state("networkidle")
            print("url", q.url)
            print(q.locator("body").inner_text()[:400])
            q.screenshot(path=os.path.join(out, "accept_4.png"), full_page=True)
        c2.storage_state(path=os.path.join(out, "mali.json"))

    elif step == "reset":
        import time
        c2 = br.new_context(viewport={"width": 1366, "height": 860}, locale="en-US")
        q = c2.new_page()
        q.goto(B + "/accounts/reset/", wait_until="networkidle")
        print(json.dumps([x for x in forms(q) if x["method"] == "post"], indent=1)[:600])
        f = q.locator("form:has(input[name=email])").first
        f.locator("input[name=email]").fill("mali@homelab.example")
        if f.locator("input[name=captcha]").count():
            import re
            html = q.locator("label[for=id_captcha] .math-captcha").evaluate("e => e.innerHTML")
            a, b = [int(x) for x in re.findall(r"\d+", re.sub(r"<svg[\s\S]*?</svg>", " ", html))[:2]]
            d = re.search(r'd="([^"]+)"', html).group(1)
            # operator icons: multiply = an X (diagonal), plus = a cross, minus = a bar
            op = "*" if "17.59" in d else ("+" if ("V19" in d or "V5" in d) else "-")
            print("captcha", a, op, b, d[:30])
            f.locator("input[name=captcha]").fill(str(a + b if op == "+" else a - b if op == "-" else a * b))
        f.locator("[type=submit]").first.click()
        q.wait_for_load_state("networkidle")
        print("url", q.url)
        for i in range(10):
            m = mails("mali@homelab.example")
            m = [x for x in m if "password" in x[0].lower() or "reset" in x[0].lower()]
            if m:
                break
            time.sleep(3)
        print("MAIL", m[0][0], m[0][2][:2])
        link = [l for l in m[0][2] if "/accounts/" in l][0].rstrip(").")
        q.goto(link, wait_until="networkidle")
        if q.get_by_role("button", name="Confirm").count() or q.locator("form[action='/accounts/complete/email/'] [type=submit]").count():
            q.locator("form[action='/accounts/complete/email/'] [type=submit]").first.click()
            q.wait_for_load_state("networkidle")
        print("url", q.url)
        NEWPW = "Mali-Translates-2026"
        q.fill("input[name=new_password1]", NEWPW)
        q.fill("input[name=new_password2]", NEWPW)
        q.locator("form:has(input[name=new_password1]) [type=submit]").first.click()
        q.wait_for_load_state("networkidle")
        print("url", q.url)
        print(q.locator("body").inner_text()[:300])
        # sign in from scratch with the new password
        c3 = br.new_context(viewport={"width": 1366, "height": 860}, locale="en-US")
        r = c3.new_page()
        r.goto(B + "/accounts/login/", wait_until="networkidle")
        r.fill("input[name=username]", "mali")
        r.fill("input[name=password]", NEWPW)
        r.locator("form:has(input[name=password]) [type=submit]").first.click()
        r.wait_for_load_state("networkidle")
        print("login url", r.url, "| signed in as mali:", "mali" in r.content())
        c3.storage_state(path=os.path.join(out, "mali.json"))

    elif step == "one":
        from urllib.parse import quote
        comp, src, dst = arg.split("|")
        pg.goto(B + "/translate/" + comp + "/th/?q=" + quote('source:="%s"' % src), wait_until="networkidle")
        print("url", pg.url)
        pg.locator("textarea[name=target_0]").first.fill(dst)
        shot(pg, "one_before")
        pg.locator("button[name=save]").first.click()
        pg.wait_for_load_state("networkidle")
        msg = pg.locator(".alert").all_inner_texts()
        print("alerts", [m.strip()[:120] for m in msg])
        shot(pg, "one_after")

    elif step == "screens":
        from urllib.parse import quote
        comp = arg
        pg.goto(B + "/translate/" + comp + "/th/?q=" + quote('source:="Ferry schedule"'), wait_until="networkidle")
        shot(pg, "s01-editor")
        pg.goto(B + "/projects/" + comp + "/", wait_until="networkidle")
        shot(pg, "s02-languages")
        pg.goto(B + "/manage/users/", wait_until="networkidle")
        reauth(pg)
        pg.goto(B + "/manage/users/", wait_until="networkidle")
        shot(pg, "s04-users")
        c2 = br.new_context(viewport={"width": 1366, "height": 860}, locale="en-US")
        q = c2.new_page()
        q.goto(B + "/accounts/login/", wait_until="networkidle")
        q.screenshot(path=os.path.join(out, "s03-sign-in.png"))

    elif step == "look":
        pg.goto(B + arg, wait_until="networkidle")
        reauth(pg)
        print("url", pg.url)
        print(json.dumps(forms(pg), indent=1))
        print(pg.locator("body").inner_text()[:1500])
        shot(pg, "look_" + arg.strip("/").replace("/", "_"), full=True)

    br.close()
