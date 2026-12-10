"""LocalAI screenshots: home, models page, a real chat answer. Run with apify/.venv python."""
from pathlib import Path
from playwright.sync_api import sync_playwright
B = "http://localhost:18080"
out = Path("apps/plainkit-localai/screenshots"); out.mkdir(parents=True, exist_ok=True)
for f in out.glob("*.png"): f.unlink()
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()
    pg.goto(B + "/app", wait_until="networkidle"); pg.wait_for_timeout(3000)
    pg.screenshot(path=str(out / "01-home.png"))
    pg.goto(B + "/app/models", wait_until="networkidle"); pg.wait_for_timeout(3000)
    pg.get_by_placeholder("Search models...").fill("gemma-3"); pg.wait_for_timeout(4000)
    pg.screenshot(path=str(out / "02-models.png"))
    pg.goto(B + "/app", wait_until="networkidle"); pg.wait_for_timeout(2500)
    box = pg.locator("textarea").first
    pg.locator("button:has-text(\"gemma-3-270m-it-qat\")").first.click(); pg.wait_for_timeout(1500); pg.get_by_text("qwen3-0.6b").first.click(); pg.wait_for_timeout(1500)
    box.fill("Give me three tips for organizing photos on a NAS."); box.press("Enter")
    pg.wait_for_timeout(8000)
    fix = pg.get_by_role("button", name="Set the window to 32768")
    if fix.count():
        fix.first.click(); pg.wait_for_timeout(4000)
        retry = pg.get_by_role("button", name="Retry")
        if retry.count(): retry.first.click()
    pg.wait_for_timeout(5000)
    for _ in range(80):
        if pg.get_by_role("button", name="Stop").count() == 0:
            break
        pg.wait_for_timeout(5000)
    pg.wait_for_timeout(3000)
    pg.screenshot(path=str(out / "03-chat.png"))
    print(pg.url)
    b.close()
