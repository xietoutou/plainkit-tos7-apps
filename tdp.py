"""TerraMaster Developer Platform Agent API helper.

python tdp.py apps                         -> list my apps
python tdp.py create <id> <arch>           -> register app (kind docker) for arch x86_64|aarch64
python tdp.py submit <id> <arch> [note]    -> create version task from the GitHub release asset, poll, confirm
python tdp.py status <id> <arch>           -> versions and review timeline
Token: C:/Users/xieto/.tdp_token. Never uses delete scopes.
"""
import io, json, subprocess, sys, time, urllib.error, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://api-developer.terra-master.com/v1"
REPO = "https://github.com/xietoutou/plainkit-tos7-apps"
TOKEN = Path("C:/Users/xieto/.tdp_token").read_text().strip()
STATE = ROOT / "tdp_apps.json"  # {"<id>|<arch>": "<entity uuid>"}


def api(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json",
                                          "Accept-Language": "en-US"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw.decode(errors="replace")


def state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def meta(app_id):
    m = json.loads((ROOT / "apps" / app_id / "app.json").read_text(encoding="utf-8"))
    m["version"] = m["app_version"] + (("." + m["pkg_rev"]) if m.get("pkg_rev") else "")
    return m


def create(app_id, arch):
    st, b = api("POST", "/apps", {"app_id": app_id, "kind": "docker", "platform": arch, "repo": REPO})
    print(st, json.dumps(b, ensure_ascii=False))
    if st == 200:
        s = state(); s[f"{app_id}|{arch}"] = b["id"]; STATE.write_text(json.dumps(s, indent=1))


def submit(app_id, arch, note=""):
    # A failed $(...) in the shell yields an empty note: refuse instead of submitting without one.
    if not note.strip():
        sys.exit("refused: empty note")
    if len(note) > 500:
        sys.exit(f"refused: note is {len(note)} characters, the limit is 500")
    uuid = state()[f"{app_id}|{arch}"]
    m = meta(app_id)
    tag = f"{app_id}-v{m['version']}"
    url = f"{REPO}/releases/download/{tag}/{app_id}_{arch}.tar.gz"
    st, b = api("POST", f"/apps/{uuid}/versions", {"tag": tag, "browser_download_url": url})
    print("start", st, b)
    if st != 202:
        return
    task = b["task_id"]
    for _ in range(150):
        time.sleep(2)
        st, t = api("GET", f"/apps/{uuid}/versions/tasks/{task}")
        if t.get("all_status") in (2, 3):
            break
    if t.get("all_status") != 2:
        for stage in t.get("steps", {}).values():
            for k, v in stage.items():
                if isinstance(v, dict) and v.get("status") == 3:
                    print("FAILED", k, v["message"], "|", v["advice"])
        print(json.dumps(t, ensure_ascii=False)[:2000])
        return
    st, r = api("GET", f"/apps/{uuid}/versions/tasks/{task}/result")
    r.pop("icon", None)
    print("parse result:", json.dumps(r, ensure_ascii=False))
    assert r["version_number"] == m["version"] and r["platform"] == arch, "parse result mismatch"
    body = {"comments": note}
    att = attachment(app_id, uuid, task)
    if att:
        body["attachment"] = att
    st, v = api("POST", f"/apps/{uuid}/versions/tasks/{task}/confirm", body or None)
    print("confirm", st, json.dumps(v, ensure_ascii=False)[:800])


def attachment(app_id, uuid, task):
    """Zip screenshots + TEST.md (if any) and upload as the submission attachment."""
    d = ROOT / "apps" / app_id
    files = sorted((d / "screenshots").glob("*.png")) if (d / "screenshots").exists() else []
    if (d / "TEST.md").exists():
        files.append(d / "TEST.md")
    if not files:
        return None
    zpath = ROOT / "dist" / f"{app_id}-review.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
    r = subprocess.run(["curl", "-sS", "-X", "POST", "-H", f"Authorization: Bearer {TOKEN}",
                        "-F", f"file=@{zpath.as_posix()};type=application/zip",
                        f"{BASE}/apps/{uuid}/versions/tasks/{task}/attachments"], capture_output=True, text=True)
    try:
        a = json.loads(r.stdout)
    except Exception:
        print("attachment upload failed:", r.stdout[:300], r.stderr[:300]); return None
    print("attachment:", a)
    return a if "url" in a else None


def status(app_id, arch):
    uuid = state()[f"{app_id}|{arch}"]
    st, vs = api("GET", f"/apps/{uuid}/versions")
    print(json.dumps(vs, ensure_ascii=False, indent=1)[:3000])
    items = vs if isinstance(vs, list) else vs.get("items", [])
    for v in items[:1]:
        st, rv = api("GET", f"/apps/{uuid}/versions/{v['id']}/reviews")
        print(json.dumps(rv, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "apps":
        print(json.dumps(api("GET", "/apps?kind=all")[1], ensure_ascii=False, indent=1))
    elif cmd == "create":
        create(sys.argv[2], sys.argv[3])
    elif cmd == "submit":
        submit(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
    elif cmd == "status":
        status(sys.argv[2], sys.argv[3])
