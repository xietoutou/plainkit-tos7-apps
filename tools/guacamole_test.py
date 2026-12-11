"""Functional test for plainkit-guacamole.

usage: guacamole_test.py <setup|use|check> <outdir> <admin-password-file>

setup: login page, wrong/default password refused, log in as guacadmin.
use:   create an SSH connection (to a throwaway sshd container named gq-sshd on
       the app network) and a second user through the REST API, open the
       connection in the browser and run a command, screenshots.
check: after reinstall, the connection and user are still there and the
       connection still works.
"""
import base64
import json
import os
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18093"
step, outdir, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
PW = open(pwfile, encoding="utf-8").read().strip()
SSH = {"hostname": "gq-sshd", "port": "2222", "username": "tester", "password": "SshTest2026x"}


def token(user="guacadmin", pw=PW):
    r = requests.post(BASE + "/api/tokens", data={"username": user, "password": pw}, timeout=30)
    return r.status_code, (r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text)


def api(method, path, tok, **kw):
    r = requests.request(method, BASE + "/api/session/data/postgresql" + path, params={"token": tok}, timeout=30, **kw)
    return r


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def browser_login(p, user="guacadmin", pw=PW):
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    page.goto(BASE + "/", wait_until="load")
    page.wait_for_selector('input[name="username"]', timeout=30000)
    return b, page


def do_login(page, user="guacadmin", pw=PW):
    page.fill('input[name="username"]', user)
    page.fill('input[name="password"]', pw)
    page.click('input[type="submit"], button[type="submit"]')


def client_url(conn_id):
    raw = f"{conn_id}\0c\0postgresql".encode()
    return BASE + "/#/client/" + base64.b64encode(raw).decode()


def open_ssh(page, conn_id, cmd, shotname):
    page.goto(client_url(conn_id), wait_until="load")
    page.wait_for_selector(".display canvas, .main canvas", timeout=60000)
    time.sleep(4)
    page.keyboard.type(cmd)
    page.keyboard.press("Enter")
    time.sleep(3)
    shot(page, shotname)


if step == "setup":
    print("default password guacadmin/guacadmin:", token(pw="guacadmin")[0])
    with sync_playwright() as p:
        b, page = browser_login(p)
        shot(page, "01-login.png")
        do_login(page)
        page.wait_for_selector(".home, .recent-connections, .user-menu", timeout=30000)
        time.sleep(2)
        shot(page, "02-home.png")
        b.close()
    st, js = token()
    print("admin token:", st, js.get("dataSource") if isinstance(js, dict) else js)

elif step == "use":
    st, js = token()
    tok = js["authToken"]
    body = {"parentIdentifier": "ROOT", "name": "NAS test shell (SSH)", "protocol": "ssh",
            "parameters": dict(SSH, **{"color-scheme": "gray-black", "font-size": "12"}),
            "attributes": {"max-connections": "", "max-connections-per-user": ""}}
    cf = os.path.join(outdir, "conn_id.txt")
    if os.path.exists(cf):  # re-run: only retake the screenshots
        conn_id = open(cf).read().strip()
    else:
        r = api("POST", "/connections", tok, json=body)
        print("create connection:", r.status_code)
        conn_id = r.json()["identifier"]
        open(cf, "w").write(conn_id)
        r = api("POST", "/users", tok, json={"username": "family", "password": "FamilyUser2026x",
                                             "attributes": {"disabled": "", "expired": ""}})
        print("create user:", r.status_code)
        r = api("PATCH", "/users/family/permissions", tok, json=[
            {"op": "add", "path": f"/connectionPermissions/{conn_id}", "value": "READ"}])
        print("grant connection to family:", r.status_code)
    with sync_playwright() as p:
        b, page = browser_login(p)
        do_login(page)
        page.wait_for_selector(".home, .recent-connections, .user-menu", timeout=30000)
        time.sleep(2)
        shot(page, "03-home-connection.png")
        open_ssh(page, conn_id, "echo hello-from-guacamole; uname -sr; whoami", "04-ssh-session.png")
        page.goto(BASE + "/#/settings/postgresql/connections", wait_until="load")
        time.sleep(3)
        shot(page, "05-connections.png")
        page.goto(BASE + "/#/settings/users", wait_until="load")
        time.sleep(3)
        shot(page, "06-users.png")
        page.goto(BASE + "/#/settings/sessions", wait_until="load")
        time.sleep(1)
        page.goto(BASE + "/#/settings/postgresql/history", wait_until="load")
        time.sleep(3)
        shot(page, "07-history.png")
        b.close()
    print("family login:", token("family", "FamilyUser2026x")[0])

elif step == "check":
    conn_id = open(os.path.join(outdir, "conn_id.txt")).read().strip()
    st, js = token()
    print("admin login after reinstall:", st)
    tok = js["authToken"]
    print("connection:", api("GET", f"/connections/{conn_id}", tok).json().get("name"))
    print("users:", sorted(api("GET", "/users", tok).json().keys()))
    print("family login:", token("family", "FamilyUser2026x")[0])
    hist = api("GET", "/history/connections", tok).json()
    print("history entries:", len(hist))
    with sync_playwright() as p:
        b, page = browser_login(p)
        do_login(page)
        page.wait_for_selector(".home, .recent-connections, .user-menu", timeout=30000)
        open_ssh(page, conn_id, "echo still-here-after-reinstall", "08-after-reinstall.png")
        b.close()
