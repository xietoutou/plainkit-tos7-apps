"""Functional test for plainkit-vane.

usage: vane_test.py <setup|use|check> <outdir> [document]

The test uses a test-only LocalAI container named vane-test-llm on the app's
network (models qwen3-1.7b and nomic-embed-text-v1.5); it is not part of the
package.
"""
import os
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18100"
LLM = "http://vane-test-llm:8080/v1"
step, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)


def shot(page, name):
    page.screenshot(path=os.path.join(outdir, name))
    print("shot", name)


def add_model(page, idx, name, key):
    page.locator("button:has-text('Add')").filter(has_not_text="Connection").nth(idx).click()
    time.sleep(2)
    dlg = page.locator("[role=dialog]").last
    dlg.locator("input").nth(0).fill(name)
    dlg.locator("input").nth(1).fill(key)
    dlg.locator("button:has-text('Add Model')").click()
    time.sleep(3)


def ask(page, question, wait=600):
    page.goto(BASE + "/", wait_until="load")
    time.sleep(8)
    page.fill("textarea[placeholder='Ask anything...']", question)
    page.keyboard.press("Enter")
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(10)
        if page.locator("text=Related").count() > 0:
            break
    time.sleep(3)
    print("answered in", int(time.time() - t0), "s")
    return page.inner_text("main") if page.query_selector("main") else page.inner_text("body")


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1440, "height": 900}, locale="en-US")
    if step == "setup":
        page.goto(BASE + "/", wait_until="load")
        time.sleep(12)
        page.click("button:has-text('Add Connection')")
        time.sleep(2)
        dlg = page.locator("[role=dialog]").last
        print("connection types:", [o.inner_text() for o in dlg.locator("select option").all()])
        dlg.locator("input[placeholder='e.g., My OpenAI Connection']").fill("Test LLM")
        dlg.locator("input[placeholder='OpenAI API Key']").fill("test-key")
        dlg.locator("input[placeholder='OpenAI Base URL']").fill(LLM)
        dlg.locator("button:has-text('Add Connection')").click()
        time.sleep(4)
        add_model(page, 0, "Qwen3 1.7B", "qwen3-1.7b")
        add_model(page, 1, "Nomic Embed v1.5", "nomic-embed-text-v1.5")
        shot(page, "01-connections.png")
        page.click("button:has-text('Next')")
        time.sleep(4)
        print("embedding default:", page.query_selector("select").input_value())
        shot(page, "02-select-models.png")
        page.click("button:has-text('Finish')")
        time.sleep(8)
        print("home:", page.inner_text("body")[:200].replace("\n", " | "))
        shot(page, "03-home.png")
        r = requests.get(BASE + "/api/discover", params={"mode": "normal"})
        print("discover (SearXNG news):", r.status_code, len(r.json().get("blogs", [])) if r.ok else r.text[:100])
    elif step == "use":
        txt = ask(page, "What is the capital of Thailand?")
        print("answer mentions Bangkok:", "Bangkok" in txt, "| sources:", txt.count("http"))
        shot(page, "04-web-answer.png")
        page.goto(BASE + "/", wait_until="load")
        time.sleep(8)
        page.set_input_files("input[type=file]", sys.argv[3])
        time.sleep(20)
        page.fill("textarea[placeholder='Ask anything...']", "According to my uploaded notes, what is the guest Wi-Fi password?")
        page.keyboard.press("Enter")
        t0 = time.time()
        while time.time() - t0 < 600 and page.locator("text=Related").count() == 0:
            time.sleep(10)
        time.sleep(3)
        txt = page.inner_text("body")
        print("document answer has the password:", "PurpleElephant42" in txt, "in", int(time.time() - t0), "s")
        shot(page, "05-document-answer.png")
        page.goto(BASE + "/discover", wait_until="load")
        time.sleep(8)
        shot(page, "06-discover.png")
        page.goto(BASE + "/library", wait_until="load")
        time.sleep(5)
        shot(page, "07-library.png")
    elif step == "check":
        page.goto(BASE + "/", wait_until="load")
        time.sleep(10)
        print("setup wizard shown again:", page.locator("text=Manage Connections").count() > 0)
        chats = requests.get(BASE + "/api/chats").json().get("chats", [])
        print("chats after reinstall:", [c["title"][:40] for c in chats])
        page.goto(BASE + "/library", wait_until="load")
        time.sleep(5)
        page.locator("text=According to my uploaded notes").first.click()
        time.sleep(6)
        print("old answer still shown:", "PurpleElephant42" in page.inner_text("body"))
        shot(page, "08-after-reinstall.png")
    b.close()
