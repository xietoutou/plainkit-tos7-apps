"""Semaphore UI functional test via LAN IP.
Usage: semaphore_test.py <step> <outdir> <password-file>
Steps: run (login, create project/key/repo/inventory/env/template through the API with the UI session,
run the template, wait for success, screenshots), check (login and list the task history)."""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://172.21.78.227:13000"
step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
PW = open(pwfile).read().strip()
os.makedirs(out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
    pg = ctx.new_page()

    def login():
        pg.goto(BASE + "/auth/login", wait_until="networkidle"); time.sleep(1)
        pg.screenshot(path=f"{out}/01-login.png")
        ins = pg.locator("input:visible")
        ins.nth(0).fill("admin"); ins.nth(1).fill(PW)
        pg.locator("button:visible", has_text="Sign In").first.click()
        pg.wait_for_url(lambda u: "/auth/login" not in u, timeout=20000); time.sleep(2)
        print("logged in ->", pg.url)

    def api(method, path, data=None):
        r = ctx.request.fetch(BASE + "/api" + path, method=method, data=data,
                              headers={"Content-Type": "application/json"})
        body = r.json() if r.headers.get("content-type", "").startswith("application/json") and r.body() else None
        print(" ", method, path, r.status)
        assert r.status < 300, r.text()[:300]
        return body

    if step == "run":
        login()
        proj = api("POST", "/projects", {"name": "Home lab"})
        pid = proj["id"]
        keys = api("GET", f"/project/{pid}/keys")
        none_key = next((k for k in keys if k["type"] == "none"), None)
        if not none_key:
            none_key = api("POST", f"/project/{pid}/keys", {"name": "None", "type": "none", "project_id": pid})
        kid = none_key["id"]
        repo = api("POST", f"/project/{pid}/repositories", {"name": "Local playbooks", "project_id": pid,
                   "git_url": "/var/lib/semaphore/demo", "git_branch": "", "ssh_key_id": kid})
        inv = api("POST", f"/project/{pid}/inventory", {"name": "This container", "project_id": pid,
                  "type": "static", "inventory": "localhost ansible_connection=local", "ssh_key_id": kid})
        env = api("POST", f"/project/{pid}/environment", {"name": "Empty", "project_id": pid, "json": "{}", "env": "{}"})
        tpl = api("POST", f"/project/{pid}/templates", {"name": "Hello from the NAS", "project_id": pid,
                  "app": "ansible", "playbook": "hello.yml", "inventory_id": inv["id"], "repository_id": repo["id"],
                  "environment_id": env["id"], "type": ""})
        task = api("POST", f"/project/{pid}/tasks", {"template_id": tpl["id"]})
        for _ in range(60):
            t = api("GET", f"/project/{pid}/tasks/{task['id']}")
            if t["status"] in ("success", "error", "stopped"):
                break
            time.sleep(2)
        print("TASK STATUS:", t["status"])
        outp = api("GET", f"/project/{pid}/tasks/{task['id']}/output")
        print("\n".join(o["output"] for o in outp)[-900:])
        pg.goto(f"{BASE}/project/{pid}/templates/{tpl['id']}", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/03-template.png")
        pg.goto(f"{BASE}/project/{pid}/history?t={task['id']}", wait_until="networkidle"); time.sleep(3)
        pg.screenshot(path=f"{out}/04-task-output.png")
        pg.goto(f"{BASE}/project/{pid}/inventory", wait_until="networkidle"); time.sleep(2)
        pg.screenshot(path=f"{out}/02-inventory.png")

    if step == "check":
        login()
        for proj in api("GET", "/projects"):
            tasks = api("GET", f"/project/{proj['id']}/tasks")
            print("project", proj["name"], "tasks:", [(t["id"], t["status"]) for t in tasks])

    b.close()
