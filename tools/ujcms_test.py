"""UJCMS package checks through the real console (the password is encrypted in the browser, so no plain HTTP login).

python ujcms_test.py login <password>        -> sign in as admin, prints OK / FAIL and the page title
python ujcms_test.py badpw                    -> a wrong password must be refused
python ujcms_test.py probe                    -> dump the login form (for writing the other modes)
python ujcms_test.py ui <pw> <outdir>         -> sign in, open console pages and the site, screenshots, outside requests
python ujcms_test.py article <pw> <title>     -> new article in the News > 国内 channel with a title image, saved and published
python ujcms_test.py find <title>             -> the article is listed on the site and found by the site search
python ujcms_test.py shots <pw> <outdir>      -> the package screenshots (fresh install)
python ujcms_test.py chpw <old> <new>         -> change the admin password in the console (personal settings)
Base URL: env UJ (default http://127.0.0.1:18207). UJ_WAIT=60 for slow (emulated ARM) installs.
"""
import os, sys, json
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = os.environ.get("UJ", "http://127.0.0.1:18207")
EXE = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
outside, errors = set(), []


def track(page):
    host = urlparse(BASE).hostname

    def on_req(r):
        h = urlparse(r.url).hostname
        if h and h != host and not r.url.startswith("data:"):
            outside.add(r.url[:120])

    def on_resp(r):
        if r.status >= 400:
            errors.append(f"{r.status} {r.url[:120]}")

    page.on("request", on_req)
    page.on("response", on_resp)


def do_login(page, pw, user="admin"):
    page.goto(BASE + "/cp/", wait_until="networkidle")
    page.fill("input[name=username]", user)
    page.fill("input[name=password]", pw)
    page.keyboard.press("Enter")
    # Wait until the sign-in form is gone or an error is shown (slow under ARM emulation).
    for _ in range(int(os.environ.get("UJ_WAIT", "15"))):
        page.wait_for_timeout(1000)
        if page.locator("input[name=password]").count() == 0 or page.locator(".el-message--error").count():
            break
    page.wait_for_timeout(1500)
    page.wait_for_load_state("networkidle")
    body = page.inner_text("body")
    ok = page.locator("input[type=password]").count() == 0
    return ok, body


def main():
    mode = sys.argv[1]
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=EXE)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, locale="zh-CN")
        page = ctx.new_page()
        page.set_default_timeout(int(os.environ.get("UJ_WAIT", "15")) * 2000)
        track(page)
        if mode == "probe":
            page.goto(BASE + "/cp/", wait_until="networkidle")
            print(page.title())
            for el in page.locator("input, button").all():
                print(el.evaluate("e => e.outerHTML.slice(0, 200)"))
            page.screenshot(path=sys.argv[2] if len(sys.argv) > 2 else "probe.png")
        elif mode == "login":
            ok, body = do_login(page, sys.argv[2])
            print("LOGIN", "OK" if ok else "FAIL", "|", body[:300].replace("\n", " "))
        elif mode == "badpw":
            ok, body = do_login(page, "Wrong-Password-123")
            print("BADPW", "ACCEPTED(bad)" if ok else "REFUSED(good)", "|", body[:300].replace("\n", " "))
        elif mode == "ui":
            out = sys.argv[3]
            os.makedirs(out, exist_ok=True)
            ok, _ = do_login(page, sys.argv[2])
            print("LOGIN", ok)
            print("URL", page.url)
            page.screenshot(path=f"{out}/console.png")
            pages = sys.argv[4].split(",") if len(sys.argv) > 4 else [
                "content/article", "content/channel", "interaction/comment", "design/theme", "file/attachment",
                "config/site-settings", "config/global-settings", "user/user", "system/health", "stat/visit-trend",
                "log/login-log", "personal"]
            for rt in pages:
                page.goto(BASE + "/cp/#/" + rt, wait_until="networkidle")
                page.wait_for_timeout(1500)
                name = rt.replace("/", "_")
                page.screenshot(path=f"{out}/{name}.png")
                print("PAGE", rt, "|", page.inner_text("body")[:160].replace("\n", " "))
            for rt in ["", "channel/news"]:
                page.goto(BASE + "/" + rt, wait_until="load"); page.wait_for_timeout(3000)
                page.screenshot(path=f"{out}/site_{rt.replace('/', '_') or 'home'}.png")
        elif mode == "article":
            title = sys.argv[3]
            ok, _ = do_login(page, sys.argv[2])
            page.goto(BASE + "/cp/#/content/article", wait_until="networkidle")
            page.wait_for_timeout(1500)
            page.get_by_text("新闻", exact=True).first.click()
            page.wait_for_timeout(1500)
            page.get_by_role("button", name="新增").first.click()
            page.wait_for_timeout(3000)
            page.locator(".el-form-item").filter(has_text="标题").locator("input.el-input__inner").first.fill(title)
            page.locator(".el-form-item").filter(has_text="栏目").locator(".el-select").first.click()
            page.wait_for_timeout(1000)
            pop = page.locator(".el-popper:visible")
            if not pop.get_by_text("国内", exact=True).first.is_visible():
                pop.locator(".el-tree-node").filter(has_text="新闻").locator(".el-tree-node__expand-icon").first.click()
                page.wait_for_timeout(800)
            pop.get_by_text("国内", exact=True).first.click()
            page.wait_for_timeout(800)
            page.locator(".el-form-item").filter(has_text="摘要").locator("textarea").first.fill("Written by the PlainKit package test.")
            png = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "plainkit-ujcms", "screenshots", "01-console.png")
            if len(sys.argv) > 4:
                png = sys.argv[4]
            page.locator("input.el-upload__input[accept*='.png']").first.set_input_files(png)
            page.wait_for_timeout(4000)
            crop = page.get_by_role("dialog", name="图片裁剪")
            if crop.count():
                crop.get_by_role("button", name="保存").click()
                page.wait_for_timeout(3000)
            frame = page.frame_locator("iframe.tox-edit-area__iframe").first
            frame.locator("body").click()
            frame.locator("body").type("This article was written by the package test. " + title)
            page.wait_for_timeout(500)
            page.locator("button:visible").filter(has_text="提交").last.click()
            page.wait_for_timeout(4000)
            page.screenshot(path="article_saved.png")
            msgs = page.locator(".el-message").all_inner_texts()
            print("ARTICLE", "|", msgs)
        elif mode == "shots":
            out = sys.argv[3]
            os.makedirs(out, exist_ok=True)
            page.goto(BASE + "/cp/", wait_until="networkidle")
            page.screenshot(path=f"{out}/01-sign-in.png")
            ok, _ = do_login(page, sys.argv[2])
            page.wait_for_timeout(1500)
            page.screenshot(path=f"{out}/02-dashboard.png")
            page.goto(BASE + "/cp/#/content/article", wait_until="networkidle")
            page.wait_for_timeout(2000)
            page.screenshot(path=f"{out}/03-articles.png")
            page.get_by_text("新闻", exact=True).first.click()
            page.wait_for_timeout(1500)
            page.get_by_role("button", name="新增").first.click()
            page.wait_for_timeout(3000)
            page.locator(".el-form-item").filter(has_text="标题").locator("input.el-input__inner").first.fill("新的文章")
            frame = page.frame_locator("iframe.tox-edit-area__iframe").first
            frame.locator("body").click()
            frame.locator("body").type("在这里写正文。")
            page.wait_for_timeout(800)
            page.screenshot(path=f"{out}/04-editor.png")
            for rt, name in [("design/theme", "05-themes"), ("content/channel", "06-channels"), ("config/site-settings", "07-site-settings")]:
                page.goto(BASE + "/cp/#/" + rt, wait_until="networkidle")
                page.wait_for_timeout(2000)
                page.screenshot(path=f"{out}/{name}.png")
            page.goto(BASE + "/", wait_until="load")
            page.wait_for_timeout(3000)
            page.screenshot(path=f"{out}/08-site.png")
        elif mode == "find":
            title = sys.argv[2]
            page.goto(BASE + "/channel/news", wait_until="load")
            page.wait_for_timeout(2000)
            print("LISTED", title in page.inner_text("body"))
            page.goto(BASE + "/search?q=" + title.split()[0], wait_until="load")
            page.wait_for_timeout(2000)
            body = page.inner_text("body")
            print("SEARCH", title in body)
            link = page.get_by_text(title).first
            if link.count():
                link.click()
                page.wait_for_timeout(3000)
                imgs = page.evaluate("() => [...document.images].map(i => [i.src, i.naturalWidth])")
                print("ARTICLE PAGE", page.url, [i for i in imgs if "/uploads/" in i[0]][:3])
        elif mode == "chpw":
            ok, _ = do_login(page, sys.argv[2])
            page.mouse.move(1390, 23)
            page.wait_for_timeout(800)
            page.mouse.click(1390, 23)
            page.wait_for_timeout(1200)
            page.locator("li:visible").filter(has_text="修改密码").first.click()
            page.wait_for_timeout(1500)
            dlg = page.locator(".el-dialog:visible").last
            print("DIALOG", dlg.inner_text()[:300].replace("\n", " "))
            pws = dlg.locator("input[type=password]")
            print("PW FIELDS", pws.count())
            vals = [sys.argv[2], sys.argv[3], sys.argv[3]]
            for i in range(pws.count()):
                pws.nth(i).fill(vals[min(i, 2)])
            dlg.locator("button").filter(has_text="提交").first.click()
            page.wait_for_timeout(3000)
            page.screenshot(path="chpw.png")
            print("CHPW MSG", page.locator(".el-message").all_inner_texts(), "| DIALOG OPEN", page.locator(".el-dialog:visible").count())
        print("OUTSIDE", json.dumps(sorted(outside), ensure_ascii=False))
        print("ERRORS", json.dumps(errors[:20], ensure_ascii=False))
        br.close()


main()
