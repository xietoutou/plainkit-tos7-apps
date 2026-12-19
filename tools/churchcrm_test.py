"""ChurchCRM package checks against a running install. <base> is http://IP:18201, <login> the
login/admin-password.txt file of the install (Username and Password lines).

python churchcrm_test.py api   <base> <login>              -> anonymous calls, wrong password and a forged cookie
                                                              are refused, logout ends the session
python churchcrm_test.py login <base> <login>              -> prints only whether the password in the file signs in
python churchcrm_test.py seed  <base> <login>              -> church information, made-up families and people, a
                                                              group with members and an event (no photos, the
                                                              coordinates are given so nothing is geocoded)
python churchcrm_test.py count <base> <login>              -> lists the families, people, groups and events
python churchcrm_test.py ui    <base> <login> [shots_dir]  -> signs in on the page (after seed), opens the dashboard,
                                                              people, a family, a person, a group, the calendar and
                                                              the system settings; prints every request to another site
"""
import http.cookiejar, json, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path


def creds(login):
    d = {}
    for line in Path(login).read_text(encoding="utf-8").splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            d[k.strip()] = v.strip()
    return d["Username"], d["Password"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class Session:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar), NoRedirect)

    def call(self, method, path, body=None, form=None):
        h = {"Accept": "application/json, text/html"}
        data = None
        if body is not None:
            h["Content-Type"] = "application/json"
            data = json.dumps(body).encode()
        elif form is not None:
            h["Content-Type"] = "application/x-www-form-urlencoded"
            data = urllib.parse.urlencode(form).encode()
        req = urllib.request.Request(self.base + path, method=method, headers=h, data=data)
        try:
            with self.op.open(req, timeout=120) as r:
                return r.status, r.read().decode(errors="replace"), r.headers.get("Location")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(errors="replace"), e.headers.get("Location")

    def login(self, user, password):
        self.call("GET", "/session/begin")
        st, txt, loc = self.call("POST", "/session/begin", form={"User": user, "Password": password})
        return st in (302, 303) and "/session/begin" not in (loc or ""), loc

    def csrf(self, path):
        st, txt, loc = self.call("GET", path)
        m = re.search(r'name="csrf_token" value="([^"]+)"', txt)
        return m.group(1) if m else None


def short(txt):
    try:
        d = json.loads(txt)
        return str(d.get("message") or d.get("error") or list(d)[:4])[:80]
    except (ValueError, AttributeError):
        t = re.sub(r"<[^>]+>|\s+", " ", txt)
        m = re.search(r"<title>(.*?)</title>", txt, re.S)
        return (m.group(1).strip() if m else t.strip())[:80]


def api(base, login):
    user, pw = creds(login)
    anon = Session(base)
    for path in ["/api/persons/latest", "/api/families/latest", "/api/groups/", "/api/events/", "/api/person/1",
                 "/admin/settings", "/dashboard", "/people/person/new"]:
        st, txt, loc = anon.call("GET", path)
        print(f"anon GET {path} -> {st} {loc or short(txt)}")
    st, txt, loc = anon.call("POST", "/api/groups/", {"groupName": "intruders"})
    print("anon create group ->", st, loc or short(txt))
    print("wrong password ->", Session(base).login(user, pw + "x"))
    print("unknown user ->", Session(base).login("nobody", pw))
    s = Session(base)
    ok, loc = s.login(user, pw)
    print("right password ->", ok, loc, [(c.name, c.domain, c.secure, c.has_nonstandard_attr("HttpOnly")) for c in s.jar])
    st, txt, loc = s.call("GET", "/api/groups/")
    print("signed in groups ->", st, short(txt))
    forged = Session(base)
    forged.op.addheaders = [("Cookie", "CRM-40d1b2d83998fabacb726e5bc3d22129=forgedforgedforgedforged12")]
    print("forged cookie ->", forged.call("GET", "/api/groups/")[0])
    st, txt, loc = s.call("GET", "/session/end")
    print("logout ->", st, loc)
    print("after logout ->", s.call("GET", "/api/groups/")[0])


FAMILIES = [
    ("Example", "12 Maple Lane", [("Alex", 1, 1, 1980), ("Jordan", 2, 2, 1982), ("Sam", 1, 3, 2012), ("Riley", 2, 3, 2015)]),
    ("Sample", "34 Oak Street", [("Taylor", 2, 1, 1975), ("Morgan", 1, 2, 1973), ("Casey", 2, 3, 2008)]),
    ("Placeholder", "56 Birch Avenue", [("Jamie", 1, 1, 1990), ("Robin", 2, 2, 1991)]),
    ("Testwell", "78 Cedar Road", [("Quinn", 2, 1, 1966)]),
]


def seed(base, login):
    user, pw = creds(login)
    s = Session(base)
    print("login", s.login(user, pw))
    tok = s.csrf("/admin/system/church-info")
    st, txt, loc = s.call("POST", "/admin/system/church-info", form={
        "csrf_token": tok, "sChurchName": "Riverside Fellowship", "sChurchAddress": "100 Example Road",
        "sChurchCity": "Springfield", "sChurchState": "IL", "sChurchZip": "12345", "sChurchCountry": "US",
        "sChurchPhone": "555-0100", "sChurchEmail": "office@riverside.example", "iChurchLatitude": "40.0",
        "iChurchLongitude": "-90.0"})
    print("church info ->", st, loc)
    people = []
    for i, (last, street, members) in enumerate(FAMILIES):
        tok = s.csrf("/people/family/new")
        form = {"csrf_token": tok, "Name": last, "Address1": street, "City": "Springfield", "State": "IL",
                "StateTextbox": "", "stateType": "dropDown", "Zip": "12345", "Country": "US",
                "HomePhone": f"555-01{10 + i}", "Latitude": f"40.0{i}", "Longitude": f"-90.0{i}",
                "SendNewsLetter": "TRUE", "FamCount": str(len(members)), "FamilySubmit": ""}
        for n, (first, gender, role, year) in enumerate(members, 1):
            form.update({f"FirstName{n}": first, f"LastName{n}": last, f"Gender{n}": gender, f"Role{n}": role,
                         f"Classification{n}": 1, f"BirthMonth{n}": (n * 3) % 12 + 1, f"BirthDay{n}": 10 + n,
                         f"BirthYear{n}": year, f"PersonID{n}": 0})
        st, txt, loc = s.call("POST", "/people/family/new", form=form)
        print("family", last, "->", st, loc)
        if loc:
            st, txt, _ = s.call("GET", urllib.parse.urlparse(loc).path)
            people += sorted(set(int(x) for x in re.findall(r"/people/person/(\d+)", txt)) - {1})
    tok = s.csrf("/people/person/new")
    st, txt, loc = s.call("POST", "/people/person/new", form={
        "csrf_token": tok, "FirstName": "Avery", "LastName": "Visitor", "Gender": 2, "Classification": 3,
        "Family": 0, "FamilyRole": 0, "Email": "avery@example.lan", "BirthMonth": 5, "BirthDay": 4,
        "BirthYear": 1999, "PersonSubmit": ""})
    print("person Avery Visitor ->", st, loc)
    people = sorted(set(people))
    print("people ids", people)
    st, txt, loc = s.call("POST", "/api/groups/", {"groupName": "Choir", "description": "Sunday choir"})
    gid = json.loads(txt).get("Id") if st == 200 else None
    print("group Choir ->", st, gid)
    for pid in people[:4]:
        st, txt, loc = s.call("POST", f"/api/groups/{gid}/addperson/{pid}", {})
        print("  add person", pid, "->", st, short(txt) if st != 200 else "")
    st, txt, loc = s.call("POST", "/api/groups/", {"groupName": "Youth Group", "description": "Teens on Fridays"})
    print("group Youth Group ->", st)
    st, txt, loc = s.call("GET", "/api/events/types")
    print("event types ->", st, short(txt))
    try:
        types = json.loads(txt)
        types = types.get("EventTypes", types) if isinstance(types, dict) else types
        tid = types[0].get("Id") or types[0].get("id")
    except (ValueError, IndexError, AttributeError, TypeError):
        tid = 1
    st, txt, loc = s.call("POST", "/api/events/quick-create", {"eventTypeId": tid, "date": "2026-12-20"})
    print("event ->", st, short(txt))
    count(base, login, s)


def count(base, login, s=None):
    if s is None:
        s = Session(base)
        user, pw = creds(login)
        print("login", s.login(user, pw))
    for path in ["/api/persons/latest", "/api/families/latest", "/api/groups/", "/api/events/"]:
        st, txt, loc = s.call("GET", path)
        names = re.findall(r'"(?:FirstName|Name|Title|GroupName|title)":"([^"]+)"', txt)
        print(path, st, len(names), sorted(set(names))[:20])


def ui(base, login, shots=None):
    from playwright.sync_api import sync_playwright
    user, pw = creds(login)
    host = urllib.parse.urlparse(base).netloc
    outside, console = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        pg.set_default_timeout(120000)
        pg.on("request", lambda r: urllib.parse.urlparse(r.url).netloc not in (host, "")
              and not r.url.startswith(("data:", "blob:")) and outside.append(r.url))
        pg.on("console", lambda m: m.type == "error" and console.append(m.text[:150]))

        def go(path, name, wait=2500):
            pg.goto(base + path)
            pg.wait_for_load_state("networkidle")
            pg.wait_for_timeout(wait)
            if shots:
                Path(shots).mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=str(Path(shots) / f"{name}.png"))
            print("page", name, pg.url.replace(base, ""), "|", pg.title())

        go("/session/begin", "01-sign-in")
        pg.fill("#UserBox", user)
        pg.fill("#PasswordBox", pw)
        pg.keyboard.press("Enter")
        pg.wait_for_url(lambda u: "/session/begin" not in u)
        pg.wait_for_load_state("networkidle")
        pg.goto(base + "/dashboard")
        pg.wait_for_load_state("networkidle")
        try:
            pg.get_by_text("Skip tour").click(timeout=8000)
            pg.wait_for_timeout(1500)
        except Exception:
            pass
        go("/dashboard", "02-dashboard")
        go("/people/list", "03-people")
        go("/people/family/1", "04-family")
        go("/people/view/2", "05-person")
        go("/groups/view/1", "06-group")
        go("/event/calendars", "07-calendar")
        go("/admin/settings", "08-settings")
        b.close()
    print("console errors:", console[:6])
    print("requests to other sites:", sorted(set(outside)) or "none")


if __name__ == "__main__":
    mode, base, login = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
    if mode == "api":
        api(base, login)
    elif mode == "login":
        user, pw = creds(login)
        print("login", Session(base).login(user, pw)[0])
    elif mode == "seed":
        seed(base, login)
    elif mode == "count":
        count(base, login)
    elif mode == "ui":
        ui(base, login, sys.argv[4] if len(sys.argv) > 4 else None)
