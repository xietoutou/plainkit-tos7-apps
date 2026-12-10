"""Pinchflat screenshots after pf_setup.py and a finished download. Run with apify/.venv python."""
from pathlib import Path
from playwright.sync_api import sync_playwright
B = "http://localhost:18945"
out = Path("apps/plainkit-pinchflat/screenshots"); out.mkdir(parents=True, exist_ok=True)
for f in out.glob("*.png"): f.unlink()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    def shot(path, name):
        pg.goto(B + path, wait_until="networkidle"); pg.wait_for_timeout(2500)
        pg.screenshot(path=str(out / name)); print(name, pg.url)
    pg.goto(B + "/", wait_until="networkidle")
    if pg.locator("text=Let's Go").count(): pg.click("text=Let's Go")
    shot("/", "01-home.png")
    shot("/sources", "02-sources.png")
    shot("/sources/1", "03-source.png")
    shot("/media_profiles/1", "04-media-profile.png")
    b.close()
