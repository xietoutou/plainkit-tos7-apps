"""Functional test for plainkit-wordpress.

usage: wordpress_test.py <setup|use|check> <outdir> <image-file>

setup: run the WordPress installer in the browser, log in.
use:   upload an image, publish a post with it, install + activate a plugin
       from wordpress.org (proves file writes work), screenshots.
check: after reinstall, post, image and plugin are still there; login works.
"""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18094"
USER, PW = "nasadmin", "WpNasTest2026!x"
step, outdir, img = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)


def shot(page, name, full=False):
    page.screenshot(path=os.path.join(outdir, name), full_page=full)
    print("shot", name)


def new_page(b):
    return b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")


def login(page):
    page.goto(BASE + "/wp-login.php", wait_until="load")
    page.fill("#user_login", USER)
    page.fill("#user_pass", PW)
    page.click("#wp-submit")
    page.wait_for_url("**/wp-admin/**", timeout=60000)


def nonce(page):
    r = page.request.get(BASE + "/wp-admin/admin-ajax.php?action=rest-nonce")
    return r.text().strip()


def rest(page, method, route, **kw):
    headers = kw.pop("headers", {})
    headers["X-WP-Nonce"] = nonce(page)
    url = BASE + "/?rest_route=" + route
    return page.request.fetch(url, method=method, headers=headers, **kw)


with sync_playwright() as p:
    b = p.chromium.launch()
    page = new_page(b)
    if step == "setup":
        t0 = time.time()
        page.goto(BASE + "/", wait_until="load")
        print("redirected to:", page.url)
        if page.locator("#language-continue").count():
            page.select_option("#language", "")  # English (United States)
            page.click("#language-continue")
            page.wait_for_selector("#weblog_title")
        page.fill("#weblog_title", "Home Lab Notes")
        page.fill("#user_login", USER)
        page.fill("#pass1", PW)
        if page.locator(".pw-checkbox").count() and page.locator(".pw-checkbox").is_visible():
            page.check(".pw-checkbox")
        page.fill("#admin_email", "admin@example.com")
        shot(page, "01-install.png")
        page.click("#submit")
        page.wait_for_selector("text=Success!", timeout=120000)
        print("install took %.0fs" % (time.time() - t0))
        login(page)
        time.sleep(2)
        shot(page, "02-dashboard.png")

    elif step == "use":
        login(page)
        data = open(img, "rb").read()
        r = rest(page, "POST", "/wp/v2/media",
                 headers={"Content-Disposition": 'attachment; filename="nas-photo.jpg"',
                          "Content-Type": "image/jpeg"}, data=data)
        print("upload media:", r.status, end=" ")
        media = r.json()
        print(media.get("id"), media.get("source_url"))
        content = ('<!-- wp:paragraph --><p>This site runs on a TerraMaster NAS. Posts, pages, '
                   'uploads and plugins are kept in DockerAppData.</p><!-- /wp:paragraph -->'
                   f'<!-- wp:image {{"id":{media["id"]}}} --><figure class="wp-block-image"><img src="{media["source_url"]}" '
                   f'alt="" class="wp-image-{media["id"]}"/></figure><!-- /wp:image -->')
        r = rest(page, "POST", "/wp/v2/posts", data=json.dumps({
            "title": "Hello from the NAS", "content": content, "status": "publish",
            "featured_media": media["id"]}), headers={"Content-Type": "application/json"})
        post = r.json()
        print("publish post:", r.status, post.get("id"), post.get("link"))
        open(os.path.join(outdir, "ids.json"), "w").write(json.dumps(
            {"post": post["id"], "media": media["id"], "src": media["source_url"], "link": post["link"]}))
        r = rest(page, "POST", "/wp/v2/plugins", data=json.dumps({"slug": "classic-widgets", "status": "active"}),
                 headers={"Content-Type": "application/json"})
        print("install plugin:", r.status, r.json().get("plugin"), r.json().get("status"))
        page.goto(BASE + "/", wait_until="load")
        time.sleep(2)
        shot(page, "03-front-page.png")
        page.goto(post["link"], wait_until="load")
        time.sleep(2)
        shot(page, "04-post.png")
        page.goto(BASE + "/wp-admin/upload.php?mode=grid", wait_until="load")
        time.sleep(3)
        shot(page, "05-media.png")
        page.goto(BASE + "/wp-admin/plugins.php", wait_until="load")
        time.sleep(1)
        shot(page, "06-plugins.png")
        page.goto(BASE + "/wp-admin/media-new.php", wait_until="load")
        lim = page.locator(".max-upload-size").inner_text()
        print("upload limit:", lim)

    elif step == "check":
        ids = json.load(open(os.path.join(outdir, "ids.json")))
        login(page)
        print("login after reinstall: ok", page.url)
        r = rest(page, "GET", f"/wp/v2/posts/{ids['post']}")
        print("post:", r.status, r.json().get("title", {}).get("rendered"))
        r = page.request.get(ids["src"])
        print("image:", r.status, r.headers.get("content-type"), len(r.body()))
        r = rest(page, "GET", "/wp/v2/plugins/classic-widgets/classic-widgets")
        print("plugin:", r.status, r.json().get("status"))
        page.goto(ids["link"], wait_until="load")
        time.sleep(2)
        shot(page, "07-after-reinstall.png")
    b.close()
