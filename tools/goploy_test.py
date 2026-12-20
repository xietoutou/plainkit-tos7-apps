"""Test helper for the plainkit-goploy package (Goploy JSON API and Chromium through Playwright).

GOPLOY_BASE=http://<lan-ip>:18214 python goploy_test.py <mode> [args]
Use a LAN address (not localhost), like http://NAS-IP.
Modes:
  login USER PW [NEWPW]               POST /user/login, print code and message (code 0 = signed in)
  call USER PW METHOD PATH [JSON]     one API call as USER (namespace 1)
  seed USER PW SSH_HOST SSH_PORT REPO add a made-up server (key /data/home/.ssh/id_ed25519, user deploy) and two
                                      projects from the git repository REPO: rsync and sftp transfer
  deploy USER PW PROJECT_ID           publish a project and wait for the result
  shot USER PW PATH OUT.png           sign in in the web page (USER "-" = no sign-in), open PATH, save a screenshot
  hosts USER PW PATH...               sign in, open the pages and list every host the browser contacted
"""
import http.cookiejar
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CHROME = r"C:\Users\xieto\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
BASE = os.environ.get("GOPLOY_BASE", "http://127.0.0.1:18214").rstrip("/")


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def req(self, method, path, data=None):
        h = {"G-N-ID": "1"}
        body = None
        if data is not None:
            body = json.dumps(data).encode()
            h["Content-Type"] = "application/json"
        r = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
        try:
            with self.op.open(r, timeout=60) as resp:
                raw = resp.read()
                st = resp.status
        except urllib.error.HTTPError as e:
            raw, st = e.read(), e.code
        try:
            return st, json.loads(raw)
        except Exception:
            return st, raw[:300]

    def login(self, user, pw, new=None):
        d = {"account": user, "password": pw}
        if new:
            d["newPassword"] = new
        return self.req("POST", "/user/login", d)


def signed_in(user, pw):
    c = Client()
    st, d = c.login(user, pw)
    if not isinstance(d, dict) or d.get("code") != 0:
        raise SystemExit(f"login {user}: {st} {d}")
    return c


def seed(c, host, port, repo):
    st, d = c.req("GET", "/server/getList")
    have = {s["name"]: s["id"] for s in (d.get("data") or {}).get("list") or []}
    sid = have.get("web-01")
    if not sid:
        srv = {"name": "web-01", "namespaceId": 1, "os": "linux", "ip": host, "port": int(port), "owner": "deploy",
               "path": "/data/home/.ssh/id_ed25519", "password": "", "description": "Made-up test web server"}
        st, d = c.req("POST", "/server/check", srv)
        print("check", st, d)
        st, d = c.req("POST", "/server/add", srv)
        print("server add", st, d)
        sid = d["data"]["id"]
    st, d = c.req("GET", "/project/getList")
    projects = {p["name"]: p["id"] for p in (d.get("data") or {}).get("list") or []}
    for name, transfer, path in [("company-site", "rsync", "/home/deploy/www/company-site"),
                                 ("docs-site", "sftp", "/home/deploy/www/docs-site")]:
        if name in projects:
            continue
        p = {"name": name, "repoType": "git", "url": repo, "label": "", "path": path, "environment": 1,
             "branch": "main", "symlinkPath": "", "symlinkBackupNumber": 0, "review": 0, "reviewURL": "",
             "script": {"afterPull": {"mode": "bash", "content": "echo build step $(date +%F) > build.txt"},
                        "afterDeploy": {"mode": "bash", "content": "ls -la", "scriptNames": []},
                        "deployFinish": {"mode": "", "content": ""}, "customVariables": []},
             "transferType": transfer, "transferOption": "-rtv --exclude .git" if transfer == "rsync" else "",
             "deployServerMode": "parallel", "serverIds": [sid], "userIds": [1], "notifyType": 0, "notifyTarget": ""}
        st, d = c.req("POST", "/project/add", p)
        print("project add", name, st, d)


def deploy(c, pid):
    st, d = c.req("POST", "/deploy/publish", {"projectId": int(pid), "branch": "main", "commit": "", "serverIds": []})
    print("publish", st, d)
    for _ in range(60):
        time.sleep(3)
        st, d = c.req("GET", "/deploy/getList")
        for p in (d.get("data") or {}).get("list") or []:
            if p["id"] == int(pid) and p.get("deployState") in (2, 3):
                print("deployState", p["deployState"], "(2 = success, 3 = fail)", p.get("lastPublishToken"))
                return
    print("timeout", d)


def text(pg):
    return " | ".join(l.strip() for l in pg.evaluate("document.body.innerText").splitlines() if l.strip())


def web_login(pg, user, pw):
    pg.goto(BASE + "/#/login", wait_until="networkidle")
    time.sleep(1)
    pg.locator("input[type=text]").first.fill(user)
    pg.locator("input[type=password]").first.fill(pw)
    pg.get_by_role("button", name="Sign in").click()
    pg.wait_for_load_state("networkidle")
    time.sleep(2)


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "login":
        st, d = Client().login(*args[:3])
        print(st, d.get("code") if isinstance(d, dict) else "", d.get("message") if isinstance(d, dict) else d)
    elif mode == "call":
        user, pw, method, path = args[:4]
        data = json.loads(args[4]) if len(args) > 4 else None
        st, d = signed_in(user, pw).req(method, path, data)
        print(st, json.dumps(d, ensure_ascii=False)[:2500] if not isinstance(d, bytes) else d)
    elif mode == "seed":
        seed(signed_in(*args[:2]), *args[2:5])
    elif mode == "deploy":
        deploy(signed_in(*args[:2]), args[2])
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=["--lang=en-US"])
            pg = b.new_page(viewport={"width": 1400, "height": 860}, locale="en-US")
            hosts = set()
            pg.on("request", lambda r: hosts.add(urllib.parse.urlsplit(r.url).netloc))
            user, pw = args[:2]
            if user != "-":
                web_login(pg, user, pw)
            if mode == "shot":
                path, out = args[2:4]
                pg.goto(BASE + path, wait_until="networkidle")
                time.sleep(2)
                print(pg.url)
                print(text(pg)[:800])
                pg.screenshot(path=out)
            elif mode == "hosts":
                for path in args[2:]:
                    pg.goto(BASE + path, wait_until="networkidle")
                    time.sleep(1)
                    print(path, "->", pg.url)
                print("hosts:", sorted(hosts))
            b.close()


if __name__ == "__main__":
    main()
