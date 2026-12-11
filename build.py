"""Build TOS 7 Docker app packages from apps/<id>/{app.json, docker-compose.yml, icon.svg}.

Output: dist/<id>_<arch>.tar.gz (+ .sha256) for x86_64 and aarch64 (or only the "arches" listed in app.json),
and apps/<id>/README.md with the permission table the guide asks for.
Usage: python build.py [app_id ...]
"""
import gzip, hashlib, io, json, re, sys, tarfile
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LANGS = ["zh-cn", "zh-hk", "en-us", "ko-kr", "ja-jp", "de-de", "fr-fr", "it-it", "es-es",
         "hu-hu", "pl-pl", "tr-tr", "ru-ru", "pt-pt", "cs-cz", "da-dk", "nl-nl", "nb-no",
         "sv-se", "el-gr", "ro-ro", "th-th", "vi-vn", "id-id", "ar-sa", "he-il"]
ARCHES = ["x86_64", "aarch64"]
PUBLISHER = "PlainKit"
REPO_URL = "https://github.com/xietoutou/plainkit-tos7-apps"
SUPPORT = REPO_URL + "/issues"
RESERVED_PORTS = {22, 80, 443, 445, 3306, 5050, 5432, 6379, 8181, 8443}


def q(s):
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    if "\n" in s or "\r" in s:
        raise ValueError("newline in lang value")
    return f'"{s}"'


def build_lang(meta):
    out = []
    en = meta["lang"]["en-us"]
    for tag in LANGS:
        t = meta["lang"].get(tag, en)
        out.append(f"[{tag}]")
        out.append(f"name = {q(meta['name'])}")
        out.append(f"auth = {q(meta['auth'])}")
        out.append(f"descript = {q(t['descript'])}")
        out.append(f"release_note = {q(t.get('release_note', ''))}")
        imp = t.get("important", "")
        imp = (imp + " " if imp else "") + f"Support / feedback: {SUPPORT}"
        out.append(f"important = {q(imp)}")
        out.append("")
    return "\n".join(out)


def build_config(meta, arch):
    app_id = meta["id"]
    version = meta["app_version"] + (("." + meta["pkg_rev"]) if meta.get("pkg_rev") else "")
    cfg = {
        "id": app_id,
        "icon": f"/images/icons/{app_id}.svg",
        "publisher": PUBLISHER,
        "path": f"http://${{ip}}:{meta['port']}",
        "exec": True,
        "open_path": True,
        "help": meta["help"],
        "version": version,
        "beta": False,
        "low_version": "7.0",
        "category": meta["category"],
        "depend": ["DockerEngine"],
        "relation": ["docker", "DockerEngine"],
        "platform": arch,
        "official": meta.get("official", ""),
        "application_type": "docker",
        "system_id": "",
        "package": "",
        "compose_project": app_id,
        "user": "1000:1000",
        "allow_open_in_mobile": True,
    }
    return json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"


def readme(meta, compose):
    port = meta["port"]
    images = ", ".join(f"`{i}`" for i in meta.get("images", [meta["image"]]))
    data = "\n".join(f"- `{p}`" for p in meta["data_paths"])
    if meta["data_paths"]:
        fs_row = f"| File System: `DockerAppData/{meta['id']}/` | Runtime data storage |"
        runtime = (f"All runtime data is written under `/Volume<N>/DockerAppData/{meta['id']}/`:\n\n{data}\n\n"
                   "No files are written outside the application data root.")
    else:
        fs_row = "| File System: None | Static web app, no data is stored on the NAS |"
        runtime = ("This app mounts no volumes and writes nothing to the NAS. "
                   + meta.get("no_data_note", "Its data stays in the user's browser."))
    icon_note = meta.get("icon_note", "The icon is the upstream project's logo.")
    extra_rows = "".join(f"| Network: Port `{e['port']}` | {e['why']} |\n" for e in meta.get("extra_ports", []))
    return f"""# {meta['name']} for TerraMaster TOS 7

Docker app package of [{meta['name']}]({meta['upstream_repo']}) for the TOS 7 App Center.
Upstream project: {meta['upstream_repo']} ({meta['upstream_license']} license). Images: {images} (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. {icon_note}

Packaged by {PUBLISHER}. Support and feedback: {SUPPORT}

## License and source

- Application: {meta['upstream_name'] if meta.get('upstream_name') else meta['name']}, {meta['upstream_license']} license, source code at {meta['upstream_repo']}.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `{port}` | Web UI access (container port mapped to host port {port}) |
{extra_rows}{fs_row}
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

{runtime}
"""


def build(app_dir):
    meta = json.loads((app_dir / "app.json").read_text(encoding="utf-8"))
    app_id = meta["id"]
    assert app_dir.name == app_id
    compose = (app_dir / "docker-compose.yml").read_text(encoding="utf-8")
    icon = (app_dir / "icon.svg").read_text(encoding="utf-8")
    # The store's parser rejects icons over 50 KB, with more than 50 elements, or with embedded bitmaps
    # (icon_validation_failed); the self-test tool does not check this.
    assert len(icon.encode("utf-8")) <= 50_000, f"icon.svg is {len(icon.encode('utf-8'))} bytes, limit 50 KB"
    n_el = len(re.findall(r"<[A-Za-z]", icon))
    assert n_el <= 50, f"icon.svg has {n_el} elements, limit 50"
    assert "<image" not in icon, "icon.svg must not embed a bitmap"
    assert meta["image"] in compose, "image mismatch between app.json and compose"
    doc = yaml.safe_load(compose)
    assert doc["x-app-meta"]["web"]["port"] == meta["port"]
    assert meta["id"] in doc["services"], "main service must be named after the app id"
    for name, svc in doc["services"].items():
        img = svc["image"]
        assert ":" in img.split("/")[-1] and not img.endswith(":latest"), f"{name}: pin the image tag"
        assert "/" not in img.split("/")[0] or img.count("/") == 1 or img.startswith("docker.io"), f"{name}: Docker Hub only"
        assert svc.get("healthcheck"), f"{name}: healthcheck required"
        u = str(svc.get("user", ""))
        assert u and not u.startswith("0") and u != "root", f"{name}: non-root user required"
        assert not svc.get("privileged") and svc.get("network_mode") != "host" and not svc.get("cap_add")
        assert svc.get("restart") == "unless-stopped", f"{name}: restart unless-stopped"
        for pm in svc.get("ports", []):
            host = int(str(pm).split(":")[0])
            assert host not in RESERVED_PORTS, f"{name}: reserved port {host}"
        for v in svc.get("volumes", []):
            assert str(v).startswith(f"/Volume1/DockerAppData/{meta['id']}/"), f"{name}: volume outside data root: {v}"
    for f in ("\r",):
        assert f not in compose and f not in icon
    lang = build_lang(meta)
    text = readme(meta, compose)
    shots = sorted((app_dir / "screenshots").glob("*.png")) if (app_dir / "screenshots").exists() else []
    if shots:
        text += "\n## Screenshots\n\n" + "\n".join(f"![{p.stem}](screenshots/{p.name})" for p in shots) + "\n"
    (app_dir / "README.md").write_text(text, encoding="utf-8", newline="\n")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    for arch in meta.get("arches", ARCHES):
        files = {
            "config.ini": build_config(meta, arch),
            f"{app_id}.lang": lang,
            f"{app_id}.svg": icon,
            "docker-compose.yml": compose,
        }
        json.loads(files["config.ini"])
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz,                 tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
            for name, text in files.items():
                data = text.encode("utf-8")
                ti = tarfile.TarInfo(name)
                ti.size = len(data)
                ti.mode = 0o644
                ti.mtime = 1767225600
                tar.addfile(ti, io.BytesIO(data))
        out = dist / f"{app_id}_{arch}.tar.gz"
        out.write_bytes(buf.getvalue())
        h = hashlib.sha256(buf.getvalue()).hexdigest()
        (dist / (out.name + ".sha256")).write_text(f"{h}  {out.name}\n", encoding="utf-8", newline="\n")
        print(out.name, len(buf.getvalue()), h[:12])


if __name__ == "__main__":
    ids = sys.argv[1:] or [p.name for p in (ROOT / "apps").iterdir() if p.is_dir()]
    for i in ids:
        build(ROOT / "apps" / i)
