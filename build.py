"""Build TOS 7 Docker app packages from apps/<id>/{app.json, docker-compose.yml, icon.svg}.

Output: dist/<id>_<arch>.tar.gz (+ .sha256) for x86_64 and aarch64,
and apps/<id>/README.md with the permission table the guide asks for.
Usage: python build.py [app_id ...]
"""
import hashlib, io, json, re, sys, tarfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LANGS = ["zh-cn", "zh-hk", "en-us", "ko-kr", "ja-jp", "de-de", "fr-fr", "it-it", "es-es",
         "hu-hu", "pl-pl", "tr-tr", "ru-ru", "pt-pt", "cs-cz", "da-dk", "nl-nl", "nb-no",
         "sv-se", "el-gr", "ro-ro", "th-th", "vi-vn", "id-id", "ar-sa", "he-il"]
ARCHES = ["x86_64", "aarch64"]
PUBLISHER = "PlainKit"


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
        out.append(f"important = {q(t.get('important', ''))}")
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
    data = "\n".join(f"- `{p}`" for p in meta["data_paths"])
    return f"""# {meta['name']} for TerraMaster TOS 7

Docker app package of [{meta['name']}]({meta['upstream_repo']}) for the TOS 7 App Center.
Upstream project: {meta['upstream_repo']} ({meta['upstream_license']} license). Image: `{meta['image']}` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream project's logo.

Packaged by {PUBLISHER}.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `{port}` | Web UI access (container port mapped to host port {port}) |
| File System: `DockerAppData/{meta['id']}/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/{meta['id']}/`:

{data}

No files are written outside the application data root.
"""


def build(app_dir):
    meta = json.loads((app_dir / "app.json").read_text(encoding="utf-8"))
    app_id = meta["id"]
    assert app_dir.name == app_id
    compose = (app_dir / "docker-compose.yml").read_text(encoding="utf-8")
    icon = (app_dir / "icon.svg").read_text(encoding="utf-8")
    assert meta["image"] in compose, "image mismatch between app.json and compose"
    assert "latest" not in meta["image"]
    assert re.search(r"^\s+user:\s*\"1000:1000\"", compose, re.M)
    assert "privileged" not in compose and "network_mode" not in compose
    assert "healthcheck" in compose
    for f in ("\r",):
        assert f not in compose and f not in icon
    lang = build_lang(meta)
    (app_dir / "README.md").write_text(readme(meta, compose), encoding="utf-8", newline="\n")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    for arch in ARCHES:
        files = {
            "config.ini": build_config(meta, arch),
            f"{app_id}.lang": lang,
            f"{app_id}.svg": icon,
            "docker-compose.yml": compose,
        }
        json.loads(files["config.ini"])
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.GNU_FORMAT) as tar:
            for name, text in files.items():
                data = text.encode("utf-8")
                ti = tarfile.TarInfo(name)
                ti.size = len(data)
                ti.mode = 0o644
                ti.mtime = int(time.time())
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
