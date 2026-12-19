"""Test the plainkit-netdisco package from Windows (needs requests; ui mode needs Playwright).

python tools/netdisco_test.py login <password>            -> sign in as admin, list the menu links
python tools/netdisco_test.py badpw                       -> a wrong password is refused
python tools/netdisco_test.py anon                        -> pages without signing in show only the login form
                                                             (run it last: the sign-in right after an anonymous
                                                             /api request is bounced once by Netdisco itself)
python tools/netdisco_test.py discover <password> <ip>    -> queue a discovery from the home page, wait for the device
python tools/netdisco_test.py chpw <old> <new>            -> change the admin password under /password
python tools/netdisco_test.py pw <password>               -> can admin sign in with it
python tools/netdisco_test.py ui <password> <out> [ip]    -> screenshots, and requests to other hosts
"""
import glob, json, os, re, sys, time, urllib.parse
import requests

B = "http://127.0.0.1:18206"
AJAX = {"X-Requested-With": "XMLHttpRequest"}   # the /ajax/ routes answer 404 without this header   # 127.0.0.1, not localhost: Python's cookie jar drops cookies for a dotless host


def login(pw, user="admin"):
    s = requests.Session()
    r = s.post(B + "/login", data={"username": user, "password": pw, "return_url": "/inventory"},
               allow_redirects=False)
    ok = r.status_code == 302 and "/login" not in (r.headers.get("Location") or "")
    if ok:
        ok = "/logout" in s.get(B + "/").text
    return s, ok


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", html, flags=re.S))).strip()


def main():
    mode = sys.argv[1]
    if mode == "login":
        s, ok = login(sys.argv[2])
        print("signed in:", ok)
        print(sorted(set(re.findall(r'href="(/(?:admin|report)[^"#?\']*)', s.get(B + "/").text)))[:12], "...")
    elif mode == "pw":
        print("sign in with", sys.argv[2][:5] + "...:", login(sys.argv[2])[1])
    elif mode == "badpw":
        print("signed in with a wrong password:", login("wrong-password-123")[1])
    elif mode == "anon":
        for p in ["/", "/inventory", "/admin/users", "/report/deviceinventory", "/ajax/content/device/details?q=1",
                  "/api/v1/object/device/1"]:
            r = requests.get(B + p, allow_redirects=False, headers=AJAX if "/ajax/" in p else {})
            print(p, r.status_code, "login form" if 'name="password"' in r.text else "no login form", len(r.text), "bytes")
    elif mode == "discover":
        s, ok = login(sys.argv[2])
        assert ok
        ip = sys.argv[3]
        r = s.post(B + "/admin/discodevs", data={"device": ip})
        print("queue discover:", r.status_code)
        for i in range(40):
            time.sleep(3)
            r = s.get(B + "/ajax/content/device/details", params={"q": ip}, headers=AJAX)
            t = text(r.text)
            if r.status_code == 200 and "lab-switch" in t:
                print(f"device page after {3 * (i + 1)} s:", t[:400])
                break
        else:
            print("device not found;", text(s.get(B + "/admin/jobqueue").text)[:600])
        r = s.get(B + "/ajax/content/device/ports", params={"q": ip}, headers=AJAX)
        print("ports tab:", r.status_code, text(r.text)[:300])
    elif mode == "chpw":
        s, ok = login(sys.argv[2])
        assert ok
        r = s.post(B + "/password", data={"old": sys.argv[2], "new": sys.argv[3], "confirm": sys.argv[3]})
        print("change password:", r.status_code, text(r.text)[-200:])
    elif mode == "ui":
        from playwright.sync_api import sync_playwright
        pw, out = sys.argv[2], sys.argv[3]
        ip = sys.argv[4] if len(sys.argv) > 4 else None
        host = urllib.parse.urlparse(B).netloc
        with sync_playwright() as p:
            exe = sorted(glob.glob(os.path.expanduser("~/AppData/Local/ms-playwright/chromium-*/chrome-win64/chrome.exe")))
            b = p.chromium.launch(executable_path=exe[-1]) if exe else p.chromium.launch()
            pg = b.new_page(viewport={"width": 1280, "height": 800}, locale="en-US")
            outside, bad = set(), []
            pg.on("request", lambda r: outside.add(urllib.parse.urlparse(r.url).netloc)
                  if urllib.parse.urlparse(r.url).netloc not in (host, "") else None)
            pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
            pg.goto(B + "/login")
            pg.wait_for_load_state("networkidle")
            pg.screenshot(path=f"{out}/01-sign-in.png")
            pg.fill("#loginuser", "admin")
            pg.fill("input[name=password]", pw)
            pg.click("button[type=submit]")
            pg.wait_for_load_state("networkidle")
            shots = [("02-home", "/")]
            if ip:
                pg.goto(B + f"/device?q={ip}")
                pg.wait_for_load_state("networkidle")
                time.sleep(1.5)
                pg.screenshot(path=f"{out}/03-device.png")
                # open Ports by its tab: a bare ?tab=ports URL shows no columns
                pg.click("a:text-is('Ports')")
                pg.wait_for_load_state("networkidle")
                time.sleep(2)
                pg.screenshot(path=f"{out}/04-ports.png")
                shots += [("05-inventory", "/inventory")]
            shots += [("06-reports", "/report/deviceinventory"), ("07-job-queue", "/admin/jobqueue"),
                      ("08-users", "/admin/users")]
            for name, path in shots:
                pg.goto(B + path)
                pg.wait_for_load_state("networkidle")
                time.sleep(1.5)
                pg.screenshot(path=f"{out}/{name}.png")
                print(name, pg.url)
            b.close()
        print("requests to other hosts:", sorted(outside) or "none", "| HTTP errors:", bad or "none")


if __name__ == "__main__":
    main()
