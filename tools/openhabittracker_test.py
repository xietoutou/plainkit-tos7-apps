"""Functional test for plainkit-openhabittracker.

usage: openhabittracker_test.py <setup|use|check> <outdir> <admin-password-file>
"""
import os
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18096"
API = BASE + "/api"
step, outdir, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
ADMIN_PW = open(pwfile, encoding="utf-8").read().strip()
USER, USER_MAIL, USER_PW = "family", "family@localhost", "HabitUser2026x"


def token(user, pw):
    r = requests.post(API + "/Auth/jwt-token", json={"username": user, "password": pw}, timeout=20)
    return r.status_code, (r.json().get("JwtToken") if r.status_code == 200 else r.text[:80])


def get(tok, kind):
    r = requests.get(API + "/DataAccess/" + kind, headers={"Authorization": "Bearer " + tok}, timeout=20)
    return [x.get("Title") for x in r.json()]


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def ui_login(page, user, pw):
    page.goto(BASE + "/login", wait_until="load")
    time.sleep(3)
    page.fill("#username", user)
    page.fill("#password", pw)
    page.click("button[type=submit]")
    time.sleep(4)


def nav(page, where):
    page.click("a.nav-link[href*=%s]" % where)
    time.sleep(2)


def add(page, kind, title):
    if not page.is_visible("input[placeholder='Add new %s']" % kind):
        page.click("text=Add new %s" % kind)
        time.sleep(1)
    page.fill("input[placeholder='Add new %s']" % kind, title)
    page.click("input[placeholder='Add new %s'] ~ button.btn-outline-primary >> nth=0" % kind)
    time.sleep(2)


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if step == "setup":
        print("admin/admin:", token("admin", "admin")[0])
        st, tok = token("admin", ADMIN_PW)
        print("admin with generated password:", st)
        page.goto(BASE + "/login", wait_until="load")
        time.sleep(3)
        shot(page, "01-login.png")
        ui_login(page, "admin", ADMIN_PW)
        nav(page, "habits")
        add(page, "habit", "Drink 8 glasses of water")
        add(page, "habit", "Walk 30 minutes")
        nav(page, "tasks")
        add(page, "task", "Renew car insurance")
        nav(page, "notes")
        add(page, "note", "Gym plan: Mon / Wed / Fri")
        print("habits:", get(tok, "habits"))
        print("tasks:", get(tok, "tasks"))
        print("notes:", get(tok, "notes"))
        nav(page, "habits")
        page.get_by_text(str(time.localtime().tm_mday), exact=True).first.click()
        time.sleep(2)
        r = requests.get(API + "/DataAccess/times", headers={"Authorization": "Bearer " + tok}, timeout=20)
        print("habit marked done today, completion records:", len(r.json()))
        shot(page, "02-habits.png")
        r = requests.post(API + "/Account/accounts", headers={"Authorization": "Bearer " + tok},
                          json={"username": USER, "email": USER_MAIL, "password": USER_PW}, timeout=20)
        print("create account family:", r.status_code, r.text[:100])
        page.click("a.nav-link[href='/account']")
        time.sleep(2)
        page.click("text=Accounts")
        time.sleep(2)
        shot(page, "03-account.png")

    elif step == "use":
        st, tok = token(USER, USER_PW)
        print("family login:", st)
        print("family sees admin habits:", get(tok, "habits"))
        ui_login(page, USER, USER_PW)
        nav(page, "habits")
        add(page, "habit", "Read 20 pages")
        print("family habits:", get(tok, "habits"))
        shot(page, "04-family-habits.png")
        nav(page, "tasks")
        add(page, "task", "Buy school supplies")
        shot(page, "05-family-tasks.png")
        st, atok = token("admin", ADMIN_PW)
        print("admin habits (unchanged):", get(atok, "habits"))

    elif step == "check":
        st, tok = token("admin", ADMIN_PW)
        print("admin login after reinstall:", st)
        print("admin habits:", get(tok, "habits"), "tasks:", get(tok, "tasks"))
        st, tok = token(USER, USER_PW)
        print("family login after reinstall:", st)
        print("family habits:", get(tok, "habits"), "tasks:", get(tok, "tasks"))
        ui_login(page, "admin", ADMIN_PW)
        nav(page, "habits")
        shot(page, "06-after-reinstall.png")
    b.close()
