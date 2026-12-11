"""Publish to github.com/xietoutou/plainkit-tos7-apps.

python publish.py push            -> create the repo if needed and push the main branch
python publish.py release <id>    -> build <id> and create GitHub Release "<id>-v<version>" with both arch packages
GitHub login comes from Git Credential Manager (same as apify/sync_github.py).
"""
import json, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OWNER, REPO = "xietoutou", "plainkit-tos7-apps"
DESCRIPTION = "PlainKit app packages for the TerraMaster TOS 7 App Center (Docker apps wrapping open-source projects)"


def token():
    out = subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True).stdout
    return next(l.split("=", 1)[1] for l in out.splitlines() if l.startswith("password="))


def gh(method, url, body=None, data=None, ctype="application/json"):
    if not url.startswith("http"):
        url = "https://api.github.com" + url
    payload = data if data is not None else (json.dumps(body).encode() if body is not None else None)
    for attempt in range(6):
        req = urllib.request.Request(url, method=method, data=payload, headers={
            "Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json", "Content-Type": ctype})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                raw = r.read()
                return r.status, (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as e:
            raw = e.read()
            return e.code, (json.loads(raw) if raw else {})
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 5:
                raise
            time.sleep(15 * (attempt + 1))


def ensure_repo():
    st, _ = gh("GET", f"/repos/{OWNER}/{REPO}")
    if st == 404:
        st, b = gh("POST", "/user/repos", {"name": REPO, "description": DESCRIPTION, "has_wiki": False,
                                            "has_projects": False, "private": False})
        if st >= 300:
            sys.exit(f"create repo failed: {st} {b.get('message')}")
        print(f"created github.com/{OWNER}/{REPO}")
    gh("PUT", f"/repos/{OWNER}/{REPO}/topics", {"names": ["terramaster", "tos7", "nas", "docker-compose", "self-hosted"]})


def push():
    ensure_repo()
    url = f"https://github.com/{OWNER}/{REPO}.git"
    for attempt in range(4):
        r = subprocess.run(["git", "-C", str(ROOT), "push", url, "main:main"], capture_output=True, text=True)
        if r.returncode == 0:
            print("pushed main")
            return
        print("push failed, retrying:", r.stderr.strip()[-200:])
        time.sleep(20)
    sys.exit("git push failed")


def release(app_id):
    subprocess.run([sys.executable, str(ROOT / "build.py"), app_id], check=True)
    meta = json.loads((ROOT / "apps" / app_id / "app.json").read_text(encoding="utf-8"))
    version = meta["app_version"] + (("." + meta["pkg_rev"]) if meta.get("pkg_rev") else "")
    tag = f"{app_id}-v{version}"
    arches = meta.get("arches", ["x86_64", "aarch64"])
    repo = f"/repos/{OWNER}/{REPO}"
    st, rel = gh("GET", f"{repo}/releases/tags/{tag}")
    if st == 200:
        sys.exit(f"release {tag} already exists: {rel['html_url']} (published assets must not change; bump pkg_rev)")
    body = (f"{meta['name']} {meta['app_version']} for TerraMaster TOS 7 (Docker app).\n\n"
            f"Upstream: {meta['upstream_repo']} ({meta['upstream_license']}). Image: `{meta['image']}`.\n\n"
            f"Assets: " + ", ".join(f"`{app_id}_{a}.tar.gz`" for a in arches) + " and their `.sha256` files.")
    st, rel = gh("POST", f"{repo}/releases", {"tag_name": tag, "target_commitish": "main", "name": tag, "body": body})
    if st >= 300:
        sys.exit(f"create release failed: {st} {rel}")
    upload = rel["upload_url"].split("{")[0]
    for arch in arches:
        for name in (f"{app_id}_{arch}.tar.gz", f"{app_id}_{arch}.tar.gz.sha256"):
            data = (ROOT / "dist" / name).read_bytes()
            ctype = "application/gzip" if name.endswith(".gz") else "text/plain"
            st, a = gh("POST", f"{upload}?name={name}", data=data, ctype=ctype)
            if st >= 300:
                sys.exit(f"upload {name} failed: {st} {a}")
            print("uploaded", a["browser_download_url"])
    print(rel["html_url"])


if __name__ == "__main__":
    if sys.argv[1] == "push":
        push()
    elif sys.argv[1] == "release":
        release(sys.argv[2])
