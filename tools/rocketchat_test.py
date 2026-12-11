"""Functional test for plainkit-rocketchat.

usage: rocketchat_test.py <setup|use|check> <outdir> <admin-password-file>
"""
import os
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18098"
API = BASE + "/api/v1"
step, outdir, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
ADMIN_PW = open(pwfile, encoding="utf-8").read().strip()
USERS = {"alice": "AliceChat2026x", "bob": "BobChat2026x"}


def login(user, pw):
    r = requests.post(API + "/login", json={"user": user, "password": pw}, timeout=30)
    if r.status_code != 200:
        return r.status_code, None
    d = r.json()["data"]
    return 200, {"X-User-Id": d["userId"], "X-Auth-Token": d["authToken"]}


def call(method, path, h, **kw):
    r = requests.request(method, API + path, headers=h, timeout=60, **kw)
    return r.status_code, (r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text)


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def ui_login(page, user, pw):
    page.goto(BASE + "/", wait_until="load")
    page.wait_for_selector("input[name=usernameOrEmail]", timeout=60000)
    time.sleep(2)
    page.click("input[name=usernameOrEmail]")
    page.keyboard.type(user)
    page.click("input[name=password]")
    page.keyboard.type(pw)
    page.click("button[type=submit]")
    page.wait_for_selector("text=Home", timeout=90000)
    time.sleep(5)


def messages(h, kind, rid):
    st, js = call("GET", "/%s.messages" % kind, h, params={"roomId": rid, "count": 50})
    return [m.get("msg") or (m.get("file") or {}).get("name") for m in js.get("messages", [])]


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if step == "setup":
        print("admin/admin:", login("admin", "admin")[0])
        st, h = login("admin", ADMIN_PW)
        print("admin with generated password:", st)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_selector("input[name=usernameOrEmail]", timeout=60000)
        time.sleep(2)
        shot(page, "01-login.png")
        ui_login(page, "admin", ADMIN_PW)
        if page.is_visible("text=Do you want to change to"):
            page.click("button:has-text('Yes')")
            time.sleep(3)
            print("Site URL warning answered: Yes")
        for _ in range(10):
            if page.is_visible("text=Unique ID change detected"):
                page.click("button:has-text('Configuration update')")
                time.sleep(2)
                page.click("button:has-text('Confirm configuration update')")
                time.sleep(3)
                print("Unique ID dialog answered: Configuration update (confirmed)")
                break
            time.sleep(1)
        shot(page, "02-home.png")
        for u, pw in USERS.items():
            st, js = call("POST", "/users.create", h, json={"username": u, "name": u.title(), "email": u + "@home.lan",
                                                            "password": pw, "verified": True})
            print("create user", u, st, js.get("success"))
        st, js = call("POST", "/groups.create", h, json={"name": "family", "members": list(USERS)})
        print("private group family:", st, js.get("success"))
        st, js = call("POST", "/chat.postMessage", h, json={"channel": "#general", "text": "Welcome to our family chat on the NAS!"})
        print("admin posts in #general:", st, js.get("success"))
        r = requests.post(API + "/users.register", json={"username": "stranger", "email": "s@example.com",
                                                         "pass": "Stranger2026x", "name": "Stranger"}, timeout=30)
        print("self-registration:", r.status_code, r.text[:120])
        st, js = call("GET", "/settings/Site_Url", h)
        print("Site_Url now:", js.get("value"))
        page.goto(BASE + "/admin/users", wait_until="load")
        time.sleep(6)
        shot(page, "03-admin-users.png")

    elif step == "use":
        ui_login(page, "alice", USERS["alice"])
        page.goto(BASE + "/channel/general", wait_until="load")
        page.wait_for_selector("textarea[name=msg]", timeout=60000)
        time.sleep(3)
        page.click("textarea[name=msg]")
        page.keyboard.type("Hi everyone, Alice here")
        page.keyboard.press("Enter")
        time.sleep(4)
        shot(page, "04-general.png")
        st, hb = login("bob", USERS["bob"])
        print("bob login:", st)
        st, js = call("GET", "/channels.info", hb, params={"roomName": "general"})
        gid = js["channel"]["_id"]
        print("bob reads #general:", messages(hb, "channels", gid)[:3])
        st, js = call("GET", "/groups.info", hb, params={"roomName": "family"})
        fid = js["group"]["_id"]
        path = os.path.join(outdir, "shopping-list.txt")
        open(path, "w").write("milk\nbread\neggs\n")
        with open(path, "rb") as f:
            st, js = call("POST", "/rooms.media/" + fid, hb, files={"file": ("shopping-list.txt", f, "text/plain")})
        print("bob uploads a file to family:", st, js.get("success") if isinstance(js, dict) else js[:100])
        st, js = call("POST", "/rooms.mediaConfirm/%s/%s" % (fid, js["file"]["_id"]), hb, json={"msg": "Shopping list for Saturday"})
        print("file posted in family:", st, js.get("success") if isinstance(js, dict) else js[:100])
        st, js = call("POST", "/im.create", hb, json={"username": "alice"})
        rid = js["room"]["_id"]
        st, js = call("POST", "/chat.postMessage", hb, json={"roomId": rid, "text": "Can you pick up the kids at 5?"})
        print("bob sends a direct message to alice:", st, js.get("success"))
        page.goto(BASE + "/group/family", wait_until="load")
        time.sleep(8)
        shot(page, "05-family-group.png")
        page.goto(BASE + "/direct/" + rid, wait_until="load")
        time.sleep(8)
        shot(page, "06-direct-message.png")

    elif step == "check":
        st, h = login("admin", ADMIN_PW)
        print("admin login after reinstall:", st)
        st, js = call("GET", "/settings/Site_Url", h)
        print("Site_Url after reinstall:", js.get("value"))
        st, ha = login("alice", USERS["alice"])
        print("alice login after reinstall:", st)
        st, js = call("GET", "/channels.info", ha, params={"roomName": "general"})
        print("#general:", messages(ha, "channels", js["channel"]["_id"])[:3])
        st, js = call("GET", "/groups.info", ha, params={"roomName": "family"})
        fid = js["group"]["_id"]
        st, js = call("GET", "/groups.files", ha, params={"roomId": fid})
        f = js["files"][0]
        r = requests.get(BASE + f["path"], headers=ha, timeout=30)
        print("file in family:", f["name"], "download:", r.status_code, repr(r.text[:20]))
        ui_login(page, "alice", USERS["alice"])
        page.goto(BASE + "/group/family", wait_until="load")
        time.sleep(8)
        shot(page, "07-after-reinstall.png")
    b.close()
