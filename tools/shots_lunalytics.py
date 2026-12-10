"""Lunalytics screenshots after setup + luna_test.py create. Run with apify/.venv python."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
B = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:12308"
out = Path("apps/plainkit-lunalytics/screenshots"); out.mkdir(parents=True, exist_ok=True)
for f in out.glob("*.png"): f.unlink()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US").new_page()
    pg.goto(B + "/login", wait_until="networkidle"); pg.wait_for_timeout(1500)
    pg.screenshot(path=str(out / "01-login.png"))
    pg.fill('#email', 'admin@example.com'); pg.get_by_text('Continue', exact=True).click(); pg.wait_for_timeout(1200)
    pg.fill('input[type=password]', 'Plainkit-2026'); pg.keyboard.press('Enter'); pg.wait_for_timeout(3000)
    pg.get_by_text('GitHub', exact=True).first.click(); pg.wait_for_timeout(3000)
    pg.screenshot(path=str(out / "02-http-monitor.png"))
    pg.get_by_text('Cloudflare DNS ping', exact=True).first.click(); pg.wait_for_timeout(3000)
    pg.screenshot(path=str(out / "03-ping-monitor.png"))
    pg.get_by_text('Add Monitor', exact=True).first.click(); pg.wait_for_timeout(1500)
    pg.screenshot(path=str(out / "04-add-monitor.png"))
    b.close()
