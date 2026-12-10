"""Pinchflat functional test: create a media profile and a source through the web UI."""
from playwright.sync_api import sync_playwright
B = "http://localhost:18945"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(locale="en-US").new_page()
    pg.goto(B + "/media_profiles/new", wait_until="networkidle")
    pg.fill("input[name='media_profile[name]']", "480p archive")
    pg.select_option("select[name='media_profile[preferred_resolution]']", "480p")
    pg.click("button:has-text('Save Media profile')"); pg.wait_for_load_state("networkidle")
    print("profile ->", pg.url)
    pg.goto(B + "/sources/new", wait_until="networkidle")
    pg.fill("input[name='source[original_url]']", "https://www.youtube.com/@jawed")
    pg.fill("input[name='source[custom_name]']", "jawed")
    pg.select_option("select[name='source[media_profile_id]']", label="480p archive")
    pg.click("button:has-text('Save Source')"); pg.wait_for_load_state("networkidle")
    print("source ->", pg.url)
    b.close()
