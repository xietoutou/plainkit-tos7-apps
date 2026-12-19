"""Test the plainkit-powerdns package (Poweradmin + PowerDNS) from Windows.

python tools/powerdns_test.py login <password>             -> sign in, print the menu links
python tools/powerdns_test.py seed <password>              -> zone home.lan with A/CNAME/TXT/MX records (idempotent)
python tools/powerdns_test.py dns [name] [type]            -> DNS query over TCP to 127.0.0.1:18205
python tools/powerdns_test.py add <password> <name> <ip>   -> add one A record to home.lan
python tools/powerdns_test.py badpw                        -> wrong password is refused
python tools/powerdns_test.py chpw <old> <new>             -> change the admin password in the web interface
python tools/powerdns_test.py pw <password>                -> can admin sign in with it
python tools/powerdns_test.py ui <password> <out_dir>      -> Playwright screenshots
"""
import os, random, re, socket, struct, sys
import requests

B = "http://127.0.0.1:18204"   # not localhost: Python's cookie jar drops cookies for a dotless host
DNS = ("127.0.0.1", 18205)


def token(html):
    return re.search(r'name="_token" value="([^"]+)"', html).group(1)


def msgs(html):
    out = []
    for m in re.findall(r'class="alert[^"]*"[^>]*>(.*?)</div', html, re.S):
        t = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m)).strip()
        if t:
            out.append(t[:200])
    return out


def login(pw, user="admin"):
    s = requests.Session()
    r = s.get(B + "/login")
    r = s.post(B + "/login", data={"_token": token(r.text), "username": user, "password": pw,
                                    "userlang": "en_EN", "authenticate": "Go"})
    ok = "/logout" in r.text
    return s, ok, r


def zone_id(s, name):
    r = s.get(B + ("/zones/reverse" if name.endswith(".arpa") and ("in-addr" in name or "ip6" in name) else "/zones/forward"))
    for zid, label in re.findall(r'name="zone_id\[\]" value="(\d+)">.*?<span[^>]*>\s*([^<\s]+)', r.text, re.S):
        if label.strip() == name:
            return zid
    return None


def add_zone(s, name):
    r = s.get(B + "/zones/add/master")
    r = s.post(B + "/zones/add/master", data={"_token": token(r.text), "domain": name, "dom_type": "NATIVE",
                                               "slave_master": "", "soa_edit_api": "", "owner": "1",
                                               "submit": "Add zone"})
    print("add zone", name, msgs(r.text))


def add_records(s, zid, records):
    r = s.get(f"{B}/zones/{zid}/records/add")
    data = {"_token": token(r.text), "domain": zid, "multi_record_mode": "1", "form_complete": "1", "commit": "1"}
    for i, (name, typ, content, prio) in enumerate(records):
        data.update({f"records[{i}][name]": name, f"records[{i}][type]": typ, f"records[{i}][content]": content,
                     f"records[{i}][prio]": str(prio), f"records[{i}][ttl]": "3600"})
    r = s.post(f"{B}/zones/{zid}/records/add", data=data)
    print("add records", [x[0] + " " + x[1] for x in records], msgs(r.text))


def qname(name):
    return b"".join(bytes([len(p)]) + p.encode() for p in name.rstrip(".").split(".")) + b"\0"


def read_name(msg, off):
    labels = []
    while True:
        n = msg[off]
        if n & 0xC0 == 0xC0:
            ptr = struct.unpack(">H", msg[off:off + 2])[0] & 0x3FFF
            labels.append(read_name(msg, ptr)[0])
            return ".".join(labels), off + 2
        off += 1
        if n == 0:
            return ".".join(labels), off
        labels.append(msg[off:off + n].decode())
        off += n


TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "PTR": 12, "MX": 15, "TXT": 16, "AAAA": 28}


def query(name, typ="A"):
    qid = random.randint(0, 65535)
    q = struct.pack(">HHHHHH", qid, 0x0000, 1, 0, 0, 0) + qname(name) + struct.pack(">HH", TYPES[typ], 1)
    with socket.create_connection(DNS, timeout=5) as c:
        c.sendall(struct.pack(">H", len(q)) + q)
        ln = struct.unpack(">H", c.recv(2))[0]
        msg = b""
        while len(msg) < ln:
            msg += c.recv(ln - len(msg))
    _, flags, qd, an, ns, ar = struct.unpack(">HHHHHH", msg[:12])
    rcode = flags & 0xF
    aa = bool(flags & 0x0400)
    off = 12
    for _ in range(qd):
        _, off = read_name(msg, off)
        off += 4
    answers = []
    for _ in range(an):
        rname, off = read_name(msg, off)
        rtype, _, ttl, rdlen = struct.unpack(">HHIH", msg[off:off + 10])
        off += 10
        rd = msg[off:off + rdlen]
        if rtype == 1:
            val = ".".join(map(str, rd))
        elif rtype in (2, 5, 12):
            val = read_name(msg, off)[0]
        elif rtype == 15:
            val = f"{struct.unpack('>H', rd[:2])[0]} {read_name(msg, off + 2)[0]}"
        elif rtype == 16:
            val = rd[1:1 + rd[0]].decode()
        else:
            val = rd.hex()
        answers.append((rname, rtype, ttl, val))
        off += rdlen
    return {"rcode": rcode, "aa": aa, "answers": answers}


def main():
    mode = sys.argv[1]
    if mode == "login":
        s, ok, r = login(sys.argv[2])
        print("signed in:", ok)
        print(sorted(set(re.findall(r'href="(/[a-z][^"#?\']*)', r.text))))
    elif mode == "badpw":
        s, ok, r = login("wrong-password-123")
        print("signed in with a wrong password:", ok, msgs(s.get(B + "/login").text))
    elif mode == "seed":
        s, ok, _ = login(sys.argv[2])
        assert ok, "login failed"
        zid = zone_id(s, "home.lan")
        if not zid:
            add_zone(s, "home.lan")
            zid = zone_id(s, "home.lan")
            add_records(s, zid, [("nas", "A", "192.168.1.10", 0), ("printer", "A", "192.168.1.20", 0),
                                 ("files", "CNAME", "nas.home.lan", 0), ("@", "TXT", "\"plainkit test\"", 0),
                                 ("@", "MX", "nas.home.lan", 10)])
        print("zone id", zid)
        r = s.get(f"{B}/zones/{zid}/edit")
        print("records page lists nas:", "192.168.1.10" in r.text, "| printer:", "192.168.1.20" in r.text)
    elif mode == "add":
        s, ok, _ = login(sys.argv[2])
        assert ok
        add_records(s, zone_id(s, "home.lan"), [(sys.argv[3], "A", sys.argv[4], 0)])
    elif mode == "chpw":
        s, ok, _ = login(sys.argv[2])
        assert ok
        r = s.get(B + "/password/change")
        r = s.post(B + "/password/change", data={"_token": token(r.text), "old_password": sys.argv[2],
                                                  "new_password": sys.argv[3], "new_password2": sys.argv[3],
                                                  "submit": "1"})
        print("change password", msgs(r.text))
    elif mode == "pw":
        print("sign in with", sys.argv[2][:5] + "...:", login(sys.argv[2])[1])
    elif mode == "ui":
        from playwright.sync_api import sync_playwright
        pw, out = sys.argv[2], sys.argv[3]
        s, ok, _ = login(pw)
        home, lab = zone_id(s, "home.lan"), zone_id(s, "lab.home.arpa")
        with sync_playwright() as p:
            import glob, urllib.parse
            exe = sorted(glob.glob(os.path.expanduser("~/AppData/Local/ms-playwright/chromium-*/chrome-win64/chrome.exe")))
            b = p.chromium.launch(executable_path=exe[-1]) if exe else p.chromium.launch()
            pg = b.new_page(viewport={"width": 1280, "height": 800}, locale="en-US")
            outside, bad = set(), []
            pg.on("request", lambda r: outside.add(urllib.parse.urlparse(r.url).netloc)
                  if urllib.parse.urlparse(r.url).netloc not in ("127.0.0.1:18204", "") else None)
            pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
            pg.goto(B + "/login")
            pg.wait_for_load_state("networkidle")
            pg.screenshot(path=f"{out}/01-sign-in.png")
            pg.fill("#username", "admin")
            pg.fill("#password", pw)
            pg.click("button[type=submit]")
            pg.wait_for_load_state("networkidle")
            shots = [("02-start", "/"), ("03-zones", "/zones/forward"), ("04-records", f"/zones/{home}/edit"),
                     ("05-add-records", f"/zones/{lab}/records/add"), ("06-reverse-zones", "/zones/reverse"),
                     ("07-add-zone", "/zones/add/master"), ("08-users", "/users"),
                     ("09-zone-templates", "/zones/templates")]
            for name, path in shots:
                pg.goto(B + path)
                pg.wait_for_load_state("networkidle")
                pg.screenshot(path=f"{out}/{name}.png")
                print(name, pg.url)
            b.close()
            print("requests to other hosts:", sorted(outside) or "none", "| HTTP errors:", bad or "none")
    elif mode == "dns":
        name = sys.argv[2] if len(sys.argv) > 2 else "nas.home.lan"
        typ = sys.argv[3] if len(sys.argv) > 3 else "A"
        print(name, typ, query(name, typ))


if __name__ == "__main__":
    main()
