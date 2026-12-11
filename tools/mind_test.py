"""Functional test for plainkit-mind.

usage: mind_test.py <setup|use|check> <outdir> <admin-password-file>

A webhook receiver container "mind-recv" (port 9000) must run on the app network;
reminders are sent to it through the Apprise URL json://mind-recv:9000/notify.
"""
import json
import os
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18095"
API = BASE + "/api"
step, outdir, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
ADMIN_PW = open(pwfile, encoding="utf-8").read().strip()
USER, USER_PW = "alice", "MindUser2026x"


def login(user, pw):
    r = requests.post(API + "/auth/login", json={"username": user, "password": pw}, timeout=20)
    return r.status_code, r.json()


def call(method, path, key, **kw):
    return requests.request(method, API + path, params={"api_key": key}, timeout=20, **kw)


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def ui_login(page, user, pw):
    page.goto(BASE + "/", wait_until="load")
    page.fill("#login-username", user)
    page.fill("#login-password", pw)
    page.keyboard.press("Enter")
    time.sleep(3)


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if step == "setup":
        print("admin/admin:", login("admin", "admin")[0])
        st, js = login("admin", ADMIN_PW)
        print("admin with generated password:", st, js.get("result", {}).get("admin"))
        page.goto(BASE + "/", wait_until="load")
        time.sleep(1)
        shot(page, "01-login.png")
        ui_login(page, "admin", ADMIN_PW)
        shot(page, "02-admin-panel.png")
        r = requests.post(API + "/user/add", json={"username": USER, "password": USER_PW}, timeout=20)
        print("create user alice:", r.status_code, r.text[:100])

    elif step == "use":
        st, js = login(USER, USER_PW)
        key = js["result"]["api_key"]
        print("alice login:", st)
        r = call("POST", "/notificationservices", key, json={"title": "Phone (webhook)", "url": "json://mind-recv:9000/notify"})
        ns = r.json()["result"]
        print("add notification service:", r.status_code, ns.get("id"))
        r = call("POST", "/notificationservices/test", key, json={"url": "json://mind-recv:9000/notify"})
        print("test notification:", r.status_code)
        due = int(time.time()) + 45
        r = call("POST", "/reminders", key, json={"title": "Take the bins out", "time": due,
                                                  "notification_services": [ns["id"]],
                                                  "text": "Sent by MIND on the NAS"})
        rem = r.json()["result"]
        print("one-time reminder:", r.status_code, rem.get("id"))
        r = call("POST", "/reminders", key, json={"title": "Back up the NAS", "time": due + 86400 * 3,
                                                  "notification_services": [ns["id"]], "text": "Weekly",
                                                  "repeat_quantity": "weeks", "repeat_interval": 1})
        print("repeating reminder:", r.status_code, r.json().get("result", {}).get("id"))
        r = call("POST", "/templates", key, json={"title": "Pay a bill", "notification_services": [ns["id"]],
                                                  "text": "Check the amount first"})
        print("template:", r.status_code)
        json.dump({"due": due}, open(os.path.join(outdir, "state.json"), "w"))
        ui_login(page, USER, USER_PW)
        shot(page, "03-reminders.png")
        page.goto(BASE + "/notificationservices", wait_until="load")
        time.sleep(2)
        shot(page, "04-notification-services.png")
        wait = due - time.time() + 40
        print("waiting %.0fs for the reminder to fire" % wait)
        time.sleep(max(0, wait))
        page.goto(BASE + "/reminders", wait_until="load")
        time.sleep(2)
        shot(page, "05-after-fired.png")
        r = call("GET", "/reminders", key)
        print("reminders now:", [x["title"] for x in r.json()["result"]])

    elif step == "check":
        st, js = login("admin", ADMIN_PW)
        print("admin login after reinstall:", st)
        st, js = login(USER, USER_PW)
        key = js["result"]["api_key"]
        print("alice login after reinstall:", st)
        print("reminders:", [x["title"] for x in call("GET", "/reminders", key).json()["result"]])
        print("services:", [x["title"] for x in call("GET", "/notificationservices", key).json()["result"]])
        print("templates:", [x["title"] for x in call("GET", "/templates", key).json()["result"]])
        ui_login(page, USER, USER_PW)
        shot(page, "06-after-reinstall.png")
    b.close()
