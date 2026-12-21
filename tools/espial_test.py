"""Test helper for the plainkit-espial package (web form sign-in and Chromium through Playwright).

ESPIAL_BASE=http://<lan-ip>:18215 python espial_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  login USER PW                       sign in with the web form, print where it lands (home = signed in)
  get USER PW PATH                    sign in, GET PATH, print status and the start of the page text
  anon PATH...                        GET each PATH without a session, print status and redirect
  note USER PW TITLE TEXT             sign in in the browser and add a note
  shot USER PW PATH OUT.png           sign in in the browser (USER "-" = no sign-in), open PATH, save a screenshot
  hosts USER PW PATH...               sign in, open the pages and list every host the browser contacted
"""
import http.cookiejar
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("ESPIAL_BASE", "http://127.0.0.1:18215").rstrip("/")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def opener(follow=True):
    jar = http.cookiejar.CookieJar()
    hs = [urllib.request.HTTPCookieProcessor(jar)]
    if not follow:
        hs.append(NoRedirect())
    return urllib.request.build_opener(*hs)


def fetch(op, path, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    try:
        with op.open(urllib.request.Request(BASE + path, data=body), timeout=30) as r:
            return r.status, r.geturl(), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location", ""), e.read().decode("utf-8", "replace")


def form_login(user, pw):
    op = opener()
    st, url, html = fetch(op, "/auth/login")
    tok = re.search(r'name="_token" value="([^"]+)"', html).group(1)
    st, url, html = fetch(op, "/auth/page/db/login", {"_token": tok, "username": user, "password": pw})
    return op, st, url, html


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def web_login(pg, user, pw):
    pg.goto(BASE + "/auth/login", wait_until="networkidle")
    pg.locator("#username").fill(user)
    pg.locator("#password").fill(pw)
    pg.locator("#password").press("Enter")
    pg.wait_for_load_state("networkidle")
    time.sleep(1)


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "login":
        op, st, url, html = form_login(*args[:2])
        print(st, url, "signed in" if "logout" in html.lower() else "not signed in")
    elif mode == "get":
        op, *_ = form_login(*args[:2])
        st, url, html = fetch(op, args[2])
        print(st, url, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))[:600])
    elif mode == "anon":
        op = opener(follow=False)
        for p in args:
            st, loc, html = fetch(op, p)
            print(st, p, "->", loc)
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=["--lang=en-US"])
            pg = b.new_page(viewport={"width": 1400, "height": 860}, locale="en-US")
            hosts = set()
            pg.on("request", lambda r: hosts.add(urllib.parse.urlsplit(r.url).netloc))
            user, pw = args[:2]
            if user != "-":
                web_login(pg, user, pw)
            if mode == "note":
                title, body = args[2:4]
                pg.goto(BASE + f"/u:{user}/notes/add", wait_until="networkidle")
                time.sleep(1)
                pg.locator("input[name=title], #title").first.fill(title)
                pg.locator("textarea").first.fill(body)
                pg.locator("input[type=submit], button[type=submit]").first.click()
                pg.wait_for_load_state("networkidle")
                time.sleep(1)
                print(pg.url)
            elif mode == "shot":
                path, out = args[2:4]
                pg.goto(BASE + path, wait_until="networkidle")
                time.sleep(2)
                print(pg.url)
                print(text(pg)[:800])
                pg.screenshot(path=out)
            elif mode == "hosts":
                for path in args[2:]:
                    pg.goto(BASE + path, wait_until="networkidle")
                    time.sleep(1)
                    print(path, "->", pg.url)
                print("hosts:", sorted(hosts))
            b.close()


if __name__ == "__main__":
    main()
