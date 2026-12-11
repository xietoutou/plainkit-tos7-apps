"""Omni-tools functional test via LAN IP.
Usage: omnitools_test.py <step> <outdir>
Steps:
  explore  list tool links on the home page
  run      use a JSON, an image, a PDF and a video tool, download results, record any request
           that leaves the NAS, screenshots
"""
import os, sys, time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:18083"
step, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US", accept_downloads=True)
    pg = ctx.new_page()
    external = set()
    pg.on("request", lambda r: urlparse(r.url).hostname not in ("172.21.78.227", None) and not r.url.startswith(("data:", "blob:")) and external.add(r.url.split("?")[0]))

    if step == "explore":
        pg.goto(BASE + "/", wait_until="networkidle"); time.sleep(2)
        pg.screenshot(path=f"{out}/01-home.png")
        links = sorted(set(pg.eval_on_selector_all("a[href]", "e => e.map(x => x.getAttribute('href'))")))
        print(len(links), [l for l in links if l.startswith("/")][:80])
        print("external:", sorted(external))
        for c in ["json", "image-generic", "pdf", "video"]:
            pg.goto(f"{BASE}/categories/{c}", wait_until="networkidle"); time.sleep(1)
            ls = sorted(set(pg.eval_on_selector_all("a[href]", "e => e.map(x => x.getAttribute('href'))")))
            print(c, [l for l in ls if l.startswith("/") and "/categories" not in l and l != "/"])

    if step == "run":
        import re, struct
        samples = sys.argv[3]  # folder with sample.png, sample.mp4
        # two small PDFs made by Chromium
        tmp = ctx.new_page()
        for i in (1, 2):
            tmp.set_content(f"<h1>Page from file {i}</h1>")
            tmp.pdf(path=os.path.join(samples, f"part{i}.pdf"))
        tmp.close()

        def tool(path, shot):
            pg.goto(BASE + path, wait_until="networkidle"); time.sleep(2)
            return shot

        def download(timeout=120000):
            with pg.expect_download(timeout=timeout) as d:
                pg.get_by_role("button", name="Download").first.click()
            f = os.path.join(out, "dl-" + d.value.suggested_filename)
            d.value.save_as(f)
            return f

        # 1. JSON prettify (text tool)
        tool("/json/prettify", None)
        areas = pg.locator("textarea:visible")
        areas.nth(0).fill('{"name":"TerraMaster","apps":["omni-tools","halo"],"ok":true}')
        time.sleep(2)
        res = areas.nth(1).input_value()
        print("json prettify:", repr(res[:80]), "| multi-line:", res.count(chr(10)) >= 4)
        pg.screenshot(path=f"{out}/02-json.png")

        # 2. Image resize
        tool("/image-generic/resize", None)
        pg.locator("input[type=file]").set_input_files(os.path.join(samples, "sample.png"))
        time.sleep(4)
        pg.screenshot(path=f"{out}/03-image-resize.png")
        f = download()
        data = open(f, "rb").read()
        w0, h0 = struct.unpack(">II", open(os.path.join(samples, "sample.png"), "rb").read()[16:24])
        w1, h1 = struct.unpack(">II", data[16:24]) if data[:4] == b"\x89PNG" else (None, None)
        print(f"image resize: {w0}x{h0} -> {w1}x{h1} ({os.path.basename(f)}, {len(data)} bytes)")

        # 3. PDF merge
        tool("/pdf/merge-pdf", None)
        pg.locator("input[type=file]").set_input_files([os.path.join(samples, "part1.pdf"), os.path.join(samples, "part2.pdf")])
        time.sleep(5)
        pg.screenshot(path=f"{out}/04-pdf-merge.png")
        f = download()
        pdf = open(f, "rb").read()
        try:
            import pypdf
            r = pypdf.PdfReader(f)
            pages = [pg_.extract_text().strip() for pg_ in r.pages]
        except ImportError:
            pages = "(install pypdf to count pages)"
        print("pdf merge:", os.path.basename(f), len(pdf), "bytes, pages:", pages)

        # 4. Video flip (ffmpeg.wasm in the browser)
        tool("/video/flip", None)
        pg.locator("input[type=file]").set_input_files(os.path.join(samples, "sample.mp4"))
        t0 = time.time()
        f = None
        try:
            f = download(timeout=240000)
        except Exception as e:
            print("video download not ready:", str(e)[:120])
        pg.screenshot(path=f"{out}/05-video-flip.png")
        if f:
            print("video flip:", os.path.basename(f), os.path.getsize(f), "bytes in", round(time.time() - t0), "s")
        print("external requests:", sorted(external))

    if step == "inspect":
        for t in sys.argv[3:]:
            pg.goto(BASE + t, wait_until="networkidle"); time.sleep(2)
            print("==", t)
            print(" inputs:", pg.eval_on_selector_all("input, textarea", "e => e.map(x => [x.tagName, x.type, x.accept, x.placeholder, x.name].join('|'))"))
            print(" buttons:", [x.strip() for x in pg.locator("button:visible").all_inner_texts() if x.strip()][:20])

    b.close()
