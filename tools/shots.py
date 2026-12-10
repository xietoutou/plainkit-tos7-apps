"""Headless screenshots of a locally running app (no screen capture).

Run with apify/.venv python:  shots.py <out_dir> <url>[@<wait_selector_or_ms>] ...
Each URL is rendered at 1440x900 and saved as 01.png, 02.png, ...
"""
import sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    for i, arg in enumerate(sys.argv[2:], 1):
        url, _, wait = arg.partition("@")
        pg.goto(url, wait_until="networkidle", timeout=120000)
        if wait.isdigit():
            pg.wait_for_timeout(int(wait))
        elif wait:
            pg.wait_for_selector(wait, timeout=60000)
        else:
            pg.wait_for_timeout(2500)
        f = out / f"{i:02d}.png"
        pg.screenshot(path=str(f))
        print(f, pg.title())
    b.close()
