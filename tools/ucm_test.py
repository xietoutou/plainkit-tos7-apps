"""Ultimate CA Manager package checks against a running install (pass Username and Password from
login/admin-password.txt). <base> is the HTTPS address of the web interface (https://IP:18197),
<pki> the plain HTTP address of the PKI endpoints (http://IP:18198).

python ucm_test.py api   <base> <user> <password>            -> anonymous and wrong-password calls are refused,
                                                                 a forged session cookie is refused
python ucm_test.py login <base> <user> <password>            -> prints only whether the password signs in
python ucm_test.py count <base> <user> <password>            -> signs in and counts CAs and certificates
python ucm_test.py keep  <base> <user> <password> <jar>      -> signs in and saves the session cookie to <jar>
python ucm_test.py reuse <base> <jar>                        -> prints whether the saved session still works
python ucm_test.py seed  <base> <pki> <user> <password>      -> creates a made-up root CA, issues two server
                                                                 certificates, revokes one, then reads the CRL
                                                                 and asks OCSP about both on the HTTP port
python ucm_test.py ui    <base> <user> <password> [shots_dir] -> signs in on the page, opens dashboard, CAs,
                                                                 certificates, one certificate, the CRL page and
                                                                 settings; prints every request to another site
"""
import base64, http.cookiejar, json, ssl, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


class Session:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),
                                              urllib.request.HTTPCookieProcessor(self.jar))
        self.csrf = None

    def call(self, method, path, body=None, raw=False):
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.csrf:
            h["X-CSRF-Token"] = self.csrf
        req = urllib.request.Request(self.base + path, method=method, headers=h,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with self.op.open(req, timeout=120) as r:
                data = r.read()
                return r.status, data if raw else json.loads(data.decode() or "{}")
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(txt)
            except ValueError:
                return e.code, {"raw": txt[:200]}

    def login(self, user, password):
        st, d = self.call("POST", "/api/v2/auth/login/password", {"username": user, "password": password})
        if st == 200:
            self.csrf = (d.get("data") or {}).get("csrf_token")
        return st, d


def msg(d):
    return d.get("message") or d.get("error") or d.get("raw") or ""


def api(base, user, password):
    anon = Session(base)
    for path in ["/api/v2/cas", "/api/v2/certificates", "/api/v2/users", "/api/v2/settings/general",
                 "/api/v2/system/backups"]:
        st, d = anon.call("GET", path)
        print(f"anon GET {path} -> {st} {msg(d)[:60]}")
    st, d = anon.call("POST", "/api/v2/cas", {"commonName": "x"})
    print("anon POST /api/v2/cas ->", st, msg(d)[:60])
    st, d = Session(base).login(user, password + "x")
    print("wrong password ->", st, msg(d)[:60])
    st, d = Session(base).login(user + "x", password)
    print("unknown user ->", st, msg(d)[:60])
    s = Session(base)
    st, d = s.login(user, password)
    print("right password ->", st, "csrf token" if s.csrf else "no csrf token")
    st, d = s.call("GET", "/api/v2/cas")
    print("signed in GET /api/v2/cas ->", st)
    nocsrf = Session(base)
    nocsrf.jar = s.jar
    nocsrf.op = s.op
    st, d = nocsrf.call("POST", "/api/v2/cas", {"commonName": "PlainKit no CSRF"})
    print("signed in POST without CSRF header ->", st, msg(d)[:60])
    forged = Session(base)
    for c in s.jar:
        v = c.value
        c2 = http.cookiejar.Cookie(c.version, c.name, v[:-4] + ("AAAA" if not v.endswith("AAAA") else "BBBB"),
                                   c.port, c.port_specified, c.domain, c.domain_specified, c.domain_initial_dot,
                                   c.path, c.path_specified, c.secure, c.expires, c.discard, c.comment,
                                   c.comment_url, c._rest)
        forged.jar.set_cookie(c2)
    st, d = forged.call("GET", "/api/v2/cas")
    print("forged session cookie GET /api/v2/cas ->", st)
    st, d = s.call("POST", "/api/v2/auth/logout", {})
    print("logout ->", st)
    st, d = s.call("GET", "/api/v2/cas")
    print("after logout GET /api/v2/cas ->", st)


def login_only(base, user, password):
    st, d = Session(base).login(user, password)
    print("signs in" if st == 200 else f"refused ({st} {msg(d)[:60]})")


def keep(base, user, password, jar):
    s = Session(base)
    s.jar = http.cookiejar.LWPCookieJar(jar)
    s.op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),
                                       urllib.request.HTTPCookieProcessor(s.jar))
    st, d = s.login(user, password)
    s.jar.save(ignore_discard=True, ignore_expires=True)
    print("signed in, session saved" if st == 200 else f"refused ({st} {msg(d)[:60]})")


def reuse(base, jar):
    s = Session(base)
    s.jar = http.cookiejar.LWPCookieJar(jar)
    s.jar.load(ignore_discard=True, ignore_expires=True)
    s.op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),
                                       urllib.request.HTTPCookieProcessor(s.jar))
    st, d = s.call("GET", "/api/v2/cas")
    print("saved session works" if st == 200 else f"saved session refused ({st} {msg(d)[:60]})")


def count(base, user, password):
    s = Session(base)
    st, d = s.login(user, password)
    if st != 200:
        print(f"refused ({st} {msg(d)[:60]})")
        return
    cas = s.call("GET", "/api/v2/cas")[1].get("data") or []
    certs = s.call("GET", "/api/v2/certificates")[1].get("data") or []
    print(f"signs in, {len(cas)} CA, {len(certs)} certificates")


def openssl(*args, data=None):
    r = subprocess.run(["openssl", *args], input=data, capture_output=True)
    return r.returncode, r.stdout, r.stderr


def seed(base, pki, user, password):
    s = Session(base)
    st, d = s.login(user, password)
    assert st == 200, (st, d)
    st, d = s.call("POST", "/api/v2/cas", {"commonName": "Example Home Lab Root CA", "organization": "Example Home Lab",
                                           "country": "DE", "keyAlgo": "EC-P256",
                                           "validityYears": 10, "type": "root"})
    print("create root CA ->", st, msg(d)[:80])
    ca = d.get("data") or {}
    ca_id = ca.get("id")
    print("  CA", ca_id, ca.get("refid") or ca.get("url_ref"), ca.get("descr") or ca.get("common_name"))
    st, d = s.call("PATCH", f"/api/v2/cas/{ca_id}", {"ocsp_enabled": True, "cdp_enabled": True})
    print("turn on OCSP and CRL for the CA ->", st, msg(d)[:80])
    ids = {}
    for cn, san in [("nas.example.lan", ["nas.example.lan", "files.example.lan"]),
                    ("old-printer.example.lan", ["old-printer.example.lan"])]:
        st, d = s.call("POST", "/api/v2/certificates", {"ca_id": ca_id, "cn": cn, "organization": "Example Home Lab",
                                                         "cert_type": "server", "san_dns": san, "validity_days": 365})
        cert = d.get("data") or {}
        ids[cn] = cert.get("id")
        print(f"issue {cn} ->", st, msg(d)[:80], "id", cert.get("id"))
    st, d = s.call("POST", f"/api/v2/certificates/{ids['old-printer.example.lan']}/revoke", {"reason": "superseded"})
    print("revoke old-printer ->", st, msg(d)[:80])
    st, d = s.call("GET", f"/api/v2/cas/{ca_id}")
    ca = d.get("data") or ca
    ref = ca.get("url_ref") or ca.get("refid")
    cdp = ca.get("cdp_urls") or ca.get("cdpUrls")
    print("  CA url ref", ref, "cdp", cdp)
    # The CA certificate and the CRL on the plain HTTP port
    tmp = Path(tempfile.mkdtemp())
    pem = None
    for path in [f"/ca/{ref}.pem", f"/ca/{ref}.crt", f"/ca/{ref}.cer"]:
        try:
            with urllib.request.urlopen(pki + path, timeout=60) as r:
                body = r.read()
            print(f"GET {pki}{path} -> {r.status} {len(body)} bytes")
            if b"BEGIN CERTIFICATE" in body:
                pem = body
            else:
                rc, out, _ = openssl("x509", "-inform", "DER", "-outform", "PEM", data=body)
                pem = out if rc == 0 else None
            if pem:
                break
        except urllib.error.HTTPError as e:
            print(f"GET {pki}{path} -> {e.code}")
    (tmp / "ca.pem").write_bytes(pem or b"")
    try:
        with urllib.request.urlopen(f"{pki}/cdp/{ref}.crl", timeout=60) as r:
            crl = r.read()
        rc, out, err = openssl("crl", "-inform", "DER", "-noout", "-text", data=crl)
        if rc != 0:
            rc, out, err = openssl("crl", "-noout", "-text", data=crl)
        txt = out.decode(errors="replace")
        print(f"GET /cdp/{ref}.crl -> {len(crl)} bytes, revoked entries:", txt.count("Serial Number:"),
              "| issuer:", next((l.strip() for l in txt.splitlines() if "Issuer:" in l), "?"))
    except urllib.error.HTTPError as e:
        print("CRL ->", e.code)
    for cn, cid in ids.items():
        st, d = s.call("GET", f"/api/v2/certificates/{cid}")
        cert = d.get("data") or {}
        cpem = next((v for v in cert.values() if isinstance(v, str) and "BEGIN CERTIFICATE" in v), "")
        if not cpem:
            for k in ("crt", "pem", "certificate"):
                v = cert.get(k)
                if isinstance(v, str) and v:
                    try:
                        cpem = base64.b64decode(v).decode()
                        break
                    except ValueError:
                        pass
        if not cpem:
            print("  no PEM in certificate fields:", sorted(cert)[:40])
        else:
            rc, out, _ = openssl("x509", "-noout", "-ext", "crlDistributionPoints,authorityInfoAccess",
                                 data=cpem.encode())
            print(f"  {cn} URLs:", " ".join(l.strip() for l in out.decode().splitlines() if "URI:" in l))
        (tmp / "leaf.pem").write_text(cpem)
        rc, out, err = openssl("ocsp", "-issuer", str(tmp / "ca.pem"), "-cert", str(tmp / "leaf.pem"),
                               "-url", f"{pki}/ocsp", "-CAfile", str(tmp / "ca.pem"), "-no_nonce")
        lines = [l.strip() for l in (out + err).decode(errors="replace").splitlines() if l.strip()]
        print(f"OCSP {cn} ->", " | ".join(lines)[:300])


def ui(base, user, password, shots=None):
    from playwright.sync_api import sync_playwright
    out = Path(shots) if shots else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    host = base.split("//")[1]
    ext = set()

    def shot(pg, name):
        pg.wait_for_timeout(1500)
        if out:
            pg.screenshot(path=str(out / name))

    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, ignore_https_errors=True, locale="en-US")
        pg = ctx.new_page()
        pg.set_default_timeout(180000)  # slow under QEMU (ARM test on x86)
        pg.on("request", lambda r: ext.add(r.url.split("?")[0])
              if host not in r.url and not r.url.startswith(("data:", "blob:")) else None)
        pg.goto(base + "/login", wait_until="networkidle")
        pg.fill("#login-user", user)
        pg.fill("#login-pass", password)
        shot(pg, "01-sign-in.png")
        pg.click("#login-submit")
        pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
        pg.wait_for_load_state("networkidle")
        print("signed in ->", pg.url)
        pg.wait_for_timeout(3000)
        closed = pg.evaluate("""() => {
            for (const b of document.querySelectorAll('button')) {
                const box = b.closest('[role=status],[role=alert],[role=dialog],aside,section,div');
                const lbl = (b.getAttribute('aria-label') || b.title || '').toLowerCase();
                if (box && /ko-fi/i.test(box.textContent) && /close|dismiss|later|fermer/.test(lbl)) { b.click(); return lbl; }
            }
            return null;
        }""")
        print("support note closed:", closed)
        shot(pg, "02-dashboard.png")
        for path, name in [("/cas", "03-cas.png"), ("/certificates", "04-certificates.png")]:
            pg.goto(base + path, wait_until="networkidle")
            print("open", path, "->", pg.url, "|", pg.title())
            shot(pg, name)
        row = pg.locator("text=nas.example.lan").first
        if row.count():
            row.click()
            pg.wait_for_load_state("networkidle")
            shot(pg, "05-certificate.png")
            print("certificate details opened")
        for path, name in [("/crl-ocsp", "06-crl-ocsp.png"), ("/settings", "07-settings.png")]:
            pg.goto(base + path, wait_until="networkidle")
            print("open", path, "->", pg.url, "|", pg.title())
            shot(pg, name)
        b.close()
    print("requests to other sites:", sorted(ext) or "none")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "api":
        api(*sys.argv[2:5])
    elif mode == "login":
        login_only(*sys.argv[2:5])
    elif mode == "keep":
        keep(*sys.argv[2:6])
    elif mode == "reuse":
        reuse(*sys.argv[2:4])
    elif mode == "count":
        count(*sys.argv[2:5])
    elif mode == "seed":
        seed(*sys.argv[2:6])
    elif mode == "ui":
        ui(*sys.argv[2:5], sys.argv[5] if len(sys.argv) > 5 else None)
    else:
        sys.exit(__doc__)
