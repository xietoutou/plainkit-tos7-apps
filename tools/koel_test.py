"""Functional test for plainkit-koel.

usage: koel_test.py <setup|use|check> <outdir> <admin-password-file> <upload-file>
"""
import os
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18099"
step, outdir, pwfile, upload = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(outdir, exist_ok=True)
ADMIN = ("admin@koel.dev", open(pwfile).read().strip())
MEMBER = ("Sam", "sam@home.lan", "Koel-Member-2026!")
J = {"Accept": "application/json"}


def api_login(email, pw):
    r = requests.post(BASE + "/api/me", json={"email": email, "password": pw}, headers=J)
    return r.status_code, (r.json() if r.ok else None)


def hdr(tok):
    return {**J, "Authorization": "Bearer " + tok["token"]}


def songs(tok):
    r = requests.get(BASE + "/api/songs", params={"page": 1, "sort": "title", "order": "asc"}, headers=hdr(tok))
    r.raise_for_status()
    return r.json()["data"]


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def ui_login(page, email, pw):
    page.goto(BASE + "/", wait_until="load")
    time.sleep(3)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", pw)
    page.click("button:has-text('Log In')")
    page.wait_for_url("**/#/home", timeout=30000)
    time.sleep(3)


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if step == "setup":
        print("default password KoelIsCool:", api_login("admin@koel.dev", "KoelIsCool")[0])
        st, tok = api_login(*ADMIN)
        print("generated password:", st)
        page.goto(BASE + "/", wait_until="load")
        time.sleep(3)
        shot(page, "01-login.png")
        ui_login(page, *ADMIN)
        page.goto(BASE + "/#/settings/media-path", wait_until="load")
        time.sleep(3)
        print("media path field:", page.input_value("input[name=media_path]"))
        page.click("button:has-text('Save & Scan')")
        for _ in range(30):
            time.sleep(2)
            if len(songs(tok)) >= 4:
                break
        print("songs after scan:", [(s["title"], s["artist_name"], s["album_name"]) for s in songs(tok)])
        time.sleep(2)
        shot(page, "02-library-scanned.png")
        page.goto(BASE + "/#/settings/users", wait_until="load")
        time.sleep(3)
        page.click("button:has-text('ADD')")
        time.sleep(2)
        dlg = page.locator("dialog[open], form").last
        dlg.locator("input[name=name]").fill(MEMBER[0])
        dlg.locator("input[name=email]").fill(MEMBER[1])
        dlg.locator("input[name=password]").fill(MEMBER[2])
        dlg.locator("button[type=submit]").click()
        time.sleep(3)
        shot(page, "03-users.png")
        print("member login:", api_login(MEMBER[1], MEMBER[2])[0])
    elif step == "use":
        st, tok = api_login(*ADMIN)
        ui_login(page, *ADMIN)
        page.goto(BASE + "/#/songs", wait_until="load")
        time.sleep(4)
        streams = []
        page.on("response", lambda r: streams.append((r.status, r.url)) if "/play/" in r.url else None)
        page.locator("article[data-testid=song-item]").filter(has_text="Morning Light").first.dblclick()
        time.sleep(6)
        print("stream responses:", [s[0] for s in streams][:3])
        print("audio playing:", page.evaluate("[...document.querySelectorAll('audio')].some(a => !a.paused && a.currentTime > 0)"))
        shot(page, "04-all-songs-playing.png")
        page.goto(BASE + "/#/upload", wait_until="load")
        time.sleep(3)
        page.set_input_files("input[type=file]", upload)
        for _ in range(30):
            time.sleep(2)
            if any(s["title"] == "Uploaded Tune" for s in songs(tok)):
                break
        print("after upload:", [s["title"] for s in songs(tok)])
        time.sleep(2)
        shot(page, "05-upload.png")
        # The member makes a playlist from the shared library.
        st, mt = api_login(MEMBER[1], MEMBER[2])
        ids = [s["id"] for s in songs(mt) if s["artist_name"] == "Test Band"]
        r = requests.post(BASE + "/api/playlists", json={"name": "Road Trip", "songs": ids}, headers=hdr(mt))
        print("member creates playlist:", r.status_code, r.text[:120])
        page.goto(BASE + "/", wait_until="load")
        page.evaluate("localStorage.clear()")
        b2 = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
        ui_login(b2, MEMBER[1], MEMBER[2])
        b2.locator("text=Road Trip").first.click()
        time.sleep(4)
        shot(b2, "06-member-playlist.png")
        b2.goto(BASE + "/#/albums", wait_until="load")
        time.sleep(4)
        shot(b2, "07-albums.png")
    elif step == "check":
        st, tok = api_login(*ADMIN)
        print("admin after reinstall:", st)
        st, mt = api_login(MEMBER[1], MEMBER[2])
        print("member after reinstall:", st)
        ss = songs(tok)
        print("songs:", [s["title"] for s in ss])
        pls = requests.get(BASE + "/api/playlists", headers=hdr(mt)).json()
        print("member playlists:", [x["name"] for x in pls])
        up = [s for s in ss if s["title"] == "Uploaded Tune"][0]
        r = requests.get(BASE + "/play/" + up["id"], params={"t": tok["audio-token"]}, headers={"Range": "bytes=0-1023"})
        print("stream uploaded song:", r.status_code, len(r.content), r.headers.get("Content-Type"))
        ui_login(page, MEMBER[1], MEMBER[2])
        page.locator("text=Road Trip").first.click()
        time.sleep(4)
        shot(page, "08-after-reinstall.png")
    b.close()
