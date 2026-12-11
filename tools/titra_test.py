"""Functional test for plainkit-titra.

usage: titra_test.py <setup|admin|use|check> <outdir>
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18097"
step, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
OWNER = ("Alex Owner", "owner@home.lan", "TitraOwner2026x")
MEMBER = ("Sam Member", "sam@home.lan", "TitraMember2026x")


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def go(page, path, wait=4):
    page.goto(BASE + path, wait_until="load")
    time.sleep(wait)


def sign_in(page, user):
    go(page, "/signIn")
    page.fill("#at-field-email", user[1])
    page.fill("#at-field-password", user[2])
    page.click("#signIn")
    time.sleep(5)
    return page.evaluate("Meteor.userId() ? (Meteor.user() || {}).isAdmin === true : null")


def sign_out(page):
    page.evaluate("Meteor.logout()")
    time.sleep(2)


def register(page, user):
    go(page, "/signIn")
    page.click("#at-signUp")
    time.sleep(2)
    page.fill("#at-field-name", user[0])
    page.fill("#at-field-email", user[1])
    page.fill("#at-field-password", user[2])
    page.fill("#at-field-password-again", user[2])
    page.click("#register")
    time.sleep(6)
    return page.evaluate("Meteor.userId()")


def create_project(page, name, customer, rate):
    go(page, "/create/project")
    page.fill("#name", name)
    page.fill("#customer", customer)
    page.fill("#rate", str(rate))
    page.click("#save")
    time.sleep(3)


def track(page, project, task, hours):
    go(page, "/tracktime")
    page.click("#project")
    page.fill("#project", project)
    time.sleep(2)
    page.click(".dropdown-menu.show >> text=%s" % project)
    time.sleep(1)
    page.fill("#task", task)
    page.fill("#hours", str(hours))
    page.click("button:has-text('Save')")
    time.sleep(3)


def entries(page):
    go(page, "/list/timecards/all", 5)
    return page.inner_text("body")


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if step == "setup":
        go(page, "/signIn")
        shot(page, "01-sign-in.png")
        print("first account registered:", bool(register(page, OWNER)))
        print("first account is admin:", page.evaluate("Meteor.user().isAdmin"))
        create_project(page, "Website redesign", "Bakery Miller", 60)
        track(page, "Website redesign", "Homepage layout", 2.5)
        track(page, "Website redesign", "Contact form", 1.25)
        body = entries(page)
        print("entries listed:", "Homepage layout" in body, "Contact form" in body)
        shot(page, "02-details.png")
        go(page, "/list/projects", 5)
        shot(page, "03-overview.png")

    elif step == "admin":
        print("owner signs in, admin:", sign_in(page, OWNER))
        go(page, "/admin", 4)
        page.check("#disableUserRegistration")
        page.click("#globalsettings button:has-text('Save')")
        time.sleep(3)
        r = page.evaluate("""() => Meteor.callAsync('adminCreateUser', {name: '%s', email: '%s', password: '%s',
            isAdmin: false, currentLanguageProject: 'Project', currentLanguageProjectDesc: ''}).then(x => 'ok ' + x, e => 'error ' + e)""" % MEMBER)
        print("admin creates account for Sam:", r[:40])
        page.click("#users-tab")
        time.sleep(3)
        shot(page, "04-admin-users.png")
        sign_out(page)
        go(page, "/signIn")
        print("Register link on the sign-in page:", page.is_visible("#at-signUp"))
        shot(page, "05-sign-in-no-register.png")
        r = page.evaluate("""() => new Promise(res => Accounts.createUser({email: 'stranger@example.com',
            password: 'Stranger2026x', profile: {name: 'Stranger'}}, e => res(e ? 'refused: ' + (e.reason || e.message) : 'accepted')))""")
        print("direct sign-up call after registration was disabled:", r)

    elif step == "use":
        print("Sam signs in, admin:", sign_in(page, MEMBER))
        create_project(page, "Garden shed", "Home", 0)
        track(page, "Garden shed", "Build the floor", 3)
        body = entries(page)
        print("Sam sees own entry:", "Build the floor" in body, "| sees owner's entries:", "Homepage layout" in body)
        shot(page, "06-member-details.png")
        go(page, "/tracktime", 4)
        shot(page, "07-track-time.png")

    elif step == "check":
        print("owner signs in after reinstall, admin:", sign_in(page, OWNER))
        body = entries(page)
        print("owner entries kept:", "Homepage layout" in body, "Contact form" in body)
        shot(page, "08-after-reinstall.png")
        sign_out(page)
        print("Sam signs in after reinstall, admin:", sign_in(page, MEMBER))
        print("Sam entry kept:", "Build the floor" in entries(page))
    b.close()
