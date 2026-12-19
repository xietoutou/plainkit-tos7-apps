"""Pixtale package checks (Python stdlib only, except the ui mode).

Usage: pixtale_test.py <mode> <base_url> <login_file> [arg]
modes: api (sign-in and access checks), seed (made-up pictures and albums),
isolation (a second user cannot see admin's photos), count, pw <password>,
ui <out_dir> (Playwright screenshots).
"""
import http.cookiejar
import json
import re
import struct
import sys
import time
import urllib.error
import urllib.request
import uuid
import zlib

mode, BASE, LOGIN = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
ARG = sys.argv[4] if len(sys.argv) > 4 else ""


def creds():
    text = open(LOGIN, encoding="utf-8").read()
    return (re.search(r"^Username: *(.*?)\r?$", text, re.M).group(1),
            re.search(r"^Password: *(.*?)\r?$", text, re.M).group(1))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def client():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect), jar


def req(op, path, data=None, headers=None, method=None):
    h = dict(headers or {})
    body = None
    if isinstance(data, (dict, list)):
        body = json.dumps(data).encode()
        h.setdefault("Content-Type", "application/json")
    elif isinstance(data, bytes):
        body = data
    r = urllib.request.Request(BASE + path, data=body, headers=h, method=method or ("POST" if body is not None else "GET"))
    try:
        resp = op.open(r, timeout=120)
        return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def api(op, path, data=None):
    st, h, b = req(op, "/api" + path, data if data is not None else {}, method="POST")
    try:
        return st, json.loads(b)
    except Exception:
        return st, b[:200]


def login(user, pw):
    op, jar = client()
    st, h, b = req(op, "/api/login", {"username": user, "password": pw})
    ok = st == 200 and any(c.name for c in jar)
    try:
        d = json.loads(b)
    except Exception:
        d = b[:100]
    return ok, st, h, d, op, jar


def png(w, h, c1, c2):
    """A made-up gradient picture."""
    rows = []
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            t = (x + y) / (w + h)
            row += bytes(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        rows.append(bytes(row))
    raw = zlib.compress(b"".join(rows), 9)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", raw) + chunk(b"IEND", b"")


def upload(op, name, data, storage_id="", album_id=""):
    boundary = "----pk" + uuid.uuid4().hex
    parts = []
    for k, v in (("lock", uuid.uuid4().hex), ("storageId", storage_id), ("albumId", album_id), ("lastModified", str(int(time.time() * 1000)))):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n'.encode() + data + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    st, h, b = req(op, "/api/photo/add", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        return st, json.loads(b)
    except Exception:
        return st, b[:200]


def photos(op, **kw):
    st, d = api(op, "/photo/list", {"size": 100, **kw})
    items = (d.get("data") or {}).get("list") or (d.get("data") or {}).get("records") or [] if isinstance(d, dict) else []
    return st, d, items


def show(ok, text):
    print(f"{'OK  ' if ok else 'FAIL'} {text}")


user, pw = creds()

if mode == "api":
    op, jar = client()
    for p in ["/photo/list", "/album/list", "/user/list", "/user/info", "/storage/list", "/dashboard/summary", "/setting/set", "/sync/getConfig"]:
        st, d = api(op, p)
        show(st in (401, 403) or (isinstance(d, dict) and d.get("code") in (401, 403)), f"anonymous POST /api{p}: {st} {str(d)[:80]}")
    st, d = api(op, "/user/add", {"username": "evetest", "password": "evepass123", "type": 1})
    show(st in (401, 403) or (isinstance(d, dict) and d.get("code") in (401, 403)), f"anonymous user/add: {st} {str(d)[:80]}")
    st, d = api(op, "/photo/publicList", {"size": 10})
    print(f"     anonymous publicList (public albums only): {st} {str(d)[:120]}")
    for p in ["/photos", "/albums", "/users", "/storage", "/settings", "/dashboard"]:
        st, h, b = req(op, p)
        show(st in (200, 404) and b"Sign in" in b or b"/auth" in b or st in (302, 307), f"anonymous page {p}: {st} (sign-in page shown: {b'username' in b})")
    for p in ["/pixtale.sqlite", "/data/pixtale.sqlite", "/media/x", "/.plainkit-admin-password"]:
        st, h, b = req(op, p)
        print(f"     anonymous {p}: {st} {len(b)} bytes")
    for u, p, what in ((user, pw + "x", "wrong password"), ("nobody", pw, "unknown user"), ("admin", "admin", "admin/admin")):
        ok, st, *_ = login(u, p)
        show(not ok, f"{what} refused: {st}")
    op2, _ = client()
    st, h, b = req(op2, "/photos", headers={"Cookie": "token=eyJhbGciOiJIUzI1NiJ9.eyJ1c2VySWQiOiIxIn0.x"})
    show(b"username" in b, f"made-up token cookie: {st}, sign-in page shown")
    ok, st, h, d, op, jar = login(user, pw)
    show(ok, f"right password: {st}")
    for line in h.get_all("Set-Cookie") or []:
        print("     cookie:", re.sub(r"=[^;]{8,}", "=<value>", line))
    st, d = api(op, "/user/info")
    show(st == 200, f"signed-in user/info: {st} {str(d)[:100]}")
    st, d = api(op, "/logout")
    print(f"     logout: {st}")
    st, d = api(op, "/user/info")
    show(st in (401, 403) or (isinstance(d, dict) and d.get("code") in (401, 403)), f"after logout: {st} {str(d)[:80]}")

elif mode == "seed":
    ok, st, h, d, op, jar = login(user, pw)
    assert ok, (st, d)
    st, d = api(op, "/storage/select")
    storages = d.get("data") if isinstance(d, dict) else []
    print("storages:", st, [(s.get("name"), s.get("storageId")) for s in storages or []])
    sid = (storages or [{}])[0].get("storageId", "")
    colors = [((32, 64, 160), (240, 200, 80)), ((20, 120, 90), (230, 240, 250)), ((150, 40, 60), (250, 180, 120)),
              ((60, 60, 70), (120, 200, 230)), ((200, 120, 30), (40, 30, 90)), ((90, 160, 60), (250, 250, 200)),
              ((30, 30, 30), (220, 80, 140)), ((10, 90, 140), (250, 220, 160))]
    sizes = [(480, 320), (320, 480), (400, 400), (520, 300), (300, 420), (480, 360), (360, 360), (440, 300)]
    ids = []
    for i, ((c1, c2), (w, hh)) in enumerate(zip(colors, sizes), 1):
        st, d = upload(op, f"example-{i:02d}.png", png(w, hh, c1, c2), sid)
        photo = (d.get("data") or {}).get("photo") if isinstance(d, dict) else None
        ok = st == 200 and photo
        show(ok, f"upload example-{i:02d}.png: {st} {'' if ok else str(d)[:160]}")
        if photo:
            ids.append(photo["photoId"])
    for name, sel in (("Example Trip", ids[:4]), ("Colour Studies", ids[4:])):
        st, d = api(op, "/album/add", {"name": name})
        aid = (d.get("data") or {}).get("albumId") if isinstance(d, dict) else None
        st2, d2 = api(op, "/album/addPhoto", {"albumIds": [aid], "photoIds": sel})
        show(st == 200 and st2 == 200, f"album {name}: {st} add {len(sel)} photos: {st2}")
    if ids:
        st, d = api(op, "/photo/favorite", {"photoIds": ids[:2], "favorite": 2, "photoId": ids[0]})
        print("     favorite:", st, str(d)[:100])

elif mode == "isolation":
    ok, st, h, d, op, jar = login(user, pw)
    assert ok
    st, d = api(op, "/user/add", {"username": "member1", "password": "member-pass-1", "type": 2})
    print("     add user member1:", st, str(d)[:120])
    ok2, st, h, d, op2, _ = login("member1", "member-pass-1")
    show(ok2, f"member1 signs in: {st}")
    st, d, items = photos(op)
    keys = [p.get("thumbnail") for p in items[:1]] + [p.get("key") for p in items[:1]] + [p.get("preview") for p in items[:1]]
    print(f"     admin sees {len(items)} photos")
    st, d, items2 = photos(op2)
    show(len(items2) == 0, f"member1 sees {len(items2)} of admin's photos")
    for k in keys:
        st, h, b = req(op2, k)
        show(st != 200 or len(b) < 100, f"member1 GET admin {k.split('/')[2]}: {st} {len(b)} bytes")
        anon, _ = client()
        st, h, b = req(anon, k)
        show(st != 200 or len(b) < 100, f"anonymous GET admin {k.split('/')[2]}: {st} {len(b)} bytes")
        st, h, b = req(op, k)
        show(st == 200 and len(b) > 100, f"admin GET {k.split('/')[2]}: {st} {len(b)} bytes {h.get('Content-Type')}")
    for p in ["/user/list", "/storage/list", "/setting/set"]:
        st, d = api(op2, p)
        show(st in (401, 403) or (isinstance(d, dict) and d.get("code") not in (200, 0)), f"member1 POST /api{p} (admin only): {st} {str(d)[:80]}")

elif mode == "count":
    ok, st, h, d, op, jar = login(user, pw)
    assert ok, (st, d)
    st, d, items = photos(op)
    st2, d2 = api(op, "/album/list")
    albums = d2.get("data") if isinstance(d2, dict) else []
    print("photos:", len(items), sorted(p.get("name") for p in items), "albums:", [a.get("name") for a in albums or []])

elif mode == "pw":
    ok, st, *_ = login(user, ARG)
    print(f"password {ARG[:3]}...: {'signs in' if ok else 'refused'} ({st})")

elif mode == "public":
    # Make "Colour Studies" public, check what an anonymous visitor gets, then make it private again.
    ok, st, h, d, op, jar = login(user, pw)
    assert ok, (st, d)
    st, d = api(op, "/album/list")
    album = next(a for a in d["data"] if a.get("name") == "Colour Studies")
    st, d, mine = photos(op)
    st, d, inalbum = photos(op, albumId=album["albumId"])
    anon, _ = client()
    st, d = api(anon, "/photo/publicList", {"size": 100})
    show(st == 200 and not (d.get("data") or {}).get("list"), f"private albums: anonymous publicList is empty ({st})")
    print("setPublic:", api(op, "/album/setPublic", {"albumId": album["albumId"], "public": 2}))
    st, d = api(anon, "/photo/publicList", {"size": 100})
    pub = (d.get("data") or {}).get("list") or []
    show({p["photoId"] for p in pub} == {p["photoId"] for p in inalbum}, f"public album: anonymous sees {len(pub)} photos, the album has {len(inalbum)}")
    print("fields an anonymous visitor gets:", sorted(pub[0].keys()) if pub else None)
    files = [f for p in pub for f in (p.get("fileList") or p.get("files") or [])]
    print("file sample:", str(pub[0])[:400] if pub else None)
    other = [p for p in mine if p["photoId"] not in {q["photoId"] for q in inalbum}]
    def keys(p):
        return re.findall(r'"(/media/[^"]+)"', json.dumps(p))
    for p in pub[:1] + other[:1]:
        for k in keys(p)[:3]:
            st2, h2, b2 = req(anon, k)
            print(f"anonymous GET {k[:60]}: {st2} {h2.get('Content-Type') if h2 else ''} in public album: {p in pub}")
    print("setPrivate:", api(op, "/album/setPublic", {"albumId": album["albumId"], "public": 1}))
    st, d = api(anon, "/photo/publicList", {"size": 100})
    show(not (d.get("data") or {}).get("list"), "private again: anonymous publicList is empty")
    for p in pub[:1]:
        for k in keys(p)[:1]:
            st2, *_ = req(anon, k)
            show(st2 != 200, f"private again: anonymous media {st2}")

elif mode == "chpw":
    ok, st, h, d, op, jar = login(user, pw)
    assert ok, (st, d)
    st, d = api(op, "/user/setUserPassword", {"password": ARG})
    print("change own password:", st, d)

elif mode == "ui":
    from playwright.sync_api import sync_playwright
    import urllib.parse
    out = ARG or "."
    outside, errors, bad = set(), [], []
    host = urllib.parse.urlparse(BASE).netloc
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800}, locale="en-US")
        pg.on("request", lambda r: outside.add(urllib.parse.urlparse(r.url).netloc) if urllib.parse.urlparse(r.url).netloc not in (host, "") else None)
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        pg.goto(BASE + "/auth")
        pg.wait_for_load_state("networkidle")
        pg.screenshot(path=f"{out}/01-sign-in.png")
        pg.fill("#username", user)
        pg.fill("#password", pw)
        pg.keyboard.press("Enter")
        pg.wait_for_url("**/photos")
        for name, path in [("02-photos", "/photos"), ("03-albums", "/albums"), ("05-favorites", "/favorites"),
                           ("06-overview", "/dashboard"), ("07-storage", "/storage"), ("08-users", "/users"),
                           ("09-settings", "/settings")]:
            pg.goto(BASE + path)
            pg.wait_for_load_state("networkidle")
            pg.wait_for_timeout(1500)
            pg.screenshot(path=f"{out}/{name}.png")
            print("shot", name)
        pg.goto(BASE + "/albums")
        pg.wait_for_load_state("networkidle")
        pg.wait_for_timeout(1000)
        cards = pg.locator("text=Example Trip")
        if cards.count():
            cards.first.click()
            pg.wait_for_load_state("networkidle")
            pg.wait_for_timeout(1500)
            pg.screenshot(path=f"{out}/04-album.png")
            print("shot 04-album", pg.url)
        b.close()
    print("outside hosts:", sorted(outside))
    print("console errors:", errors[:10])
    print("responses >= 400:", bad[:10])
