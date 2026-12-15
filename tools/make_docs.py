"""Generate the GitHub Pages help site in docs/ (served at https://xietoutou.github.io/plainkit-tos7-apps/).

docs/index.html          -> list of all apps
docs/privacy/index.html  -> PRIVACY.md rendered
docs/<id>/index.html     -> rendered help page for each app (used as config.ini "help" when upstream
                            only has source pages on a code-hosting site, review item P2)
Usage: python tools/make_docs.py
"""
import html, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPO_URL = "https://github.com/xietoutou/plainkit-tos7-apps"
SUPPORT = REPO_URL + "/issues"
LAN = ("For a trusted local network: the web page uses plain HTTP, so for access from outside use the TOS "
       "reverse proxy with HTTPS or a VPN, and change any initial password after the first sign-in.")

CSS = """body{font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:820px;margin:2rem auto;
padding:0 1.2rem;color:#1f2933;background:#fff}h1{font-size:1.8rem;margin-bottom:.2rem}h2{font-size:1.25rem;
margin-top:2rem;border-bottom:1px solid #e4e7eb;padding-bottom:.3rem}code{background:#f0f2f5;padding:.1rem .3rem;
border-radius:4px;font-size:.92em;overflow-wrap:anywhere}a{color:#1d4ed8}.sub{color:#52606d;margin-top:0}
li{margin:.3rem 0}table{border-collapse:collapse;width:100%}td{padding:.35rem .5rem;border-bottom:1px solid #e4e7eb;
vertical-align:top}footer{margin-top:3rem;color:#7b8794;font-size:.9rem}"""


def page(title, body):
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body>\n{body}\n"
            f'<footer>PlainKit packages for TerraMaster TOS 7 · <a href="{REPO_URL}">Source</a> · '
            f'<a href="{SUPPORT}">Support</a></footer></body></html>\n')


def inline(text):
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r'(?<!href=")(?<!">)(https?://[^\s<),]+[^\s<),.])', r'<a href="\1">\1</a>', t)
    return t


def md_to_html(md):
    """Enough Markdown for PRIVACY.md: headings, paragraphs, '- ' lists with indented continuation lines."""
    out, para, items = [], [], []

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>"); para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"); items.clear()

    for line in md.splitlines():
        if not line.strip():
            flush()
        elif line.startswith("#"):
            flush()
            n = len(line) - len(line.lstrip("#"))
            out.append(f"<h{n}>{inline(line[n:].strip())}</h{n}>")
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:].strip())
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            para.append(line.strip())
    flush()
    return "\n".join(out)


def app_page(m):
    en = m["lang"]["en-us"]
    name, app_id, port = m["name"], m["id"], m["port"]
    imp = en.get("important", "")
    data = m.get("data_paths", [])
    rows = [("Open", f"<code>http://&lt;NAS-IP&gt;:{port}</code> (or the app icon in the TOS desktop)"),
            ("Data folder", f"<code>/Volume&lt;N&gt;/DockerAppData/{app_id}/</code>" if data
             else html.escape(m.get("no_data_note", "This app stores no data on the NAS."))),
            ("Upstream project", f'<a href="{html.escape(m["upstream_repo"])}">{html.escape(m["upstream_repo"])}</a>'
             f' ({html.escape(m["upstream_license"])} license)'),
            ("Upstream documentation", f'<a href="{html.escape(m["help"])}">{html.escape(m["help"])}</a>'),
            ("Version", html.escape(m["app_version"] + (("." + m["pkg_rev"]) if m.get("pkg_rev") else "")))]
    body = [f"<h1>{html.escape(name)}</h1>",
            f'<p class="sub">Help for the PlainKit package <code>{app_id}</code> in the TerraMaster TOS 7 App Center</p>',
            "<h2>What it is</h2>", f"<p>{inline(en['descript'])}</p>"]
    if imp:
        body += ["<h2>Getting started and important notes</h2>", f"<p>{inline(imp)}</p>"]
    body += ["<h2>Network and security</h2>", f"<p>{html.escape(LAN)}</p>",
             "<h2>Details</h2>", "<table>" + "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows) + "</table>",
             "<h2>Removing the app and its data</h2>",
             f"<p>Uninstall the app in the App Center. This keeps the data folder, so a reinstall continues where you "
             f"left off. To delete everything, also delete <code>/Volume&lt;N&gt;/DockerAppData/{app_id}/</code> in "
             f"File Manager.</p>",
             "<h2>Privacy and support</h2>",
             f'<p>See the <a href="../privacy/">privacy policy</a>. Questions and problems: '
             f'<a href="{SUPPORT}">{SUPPORT}</a></p>']
    return page(f"{name} - PlainKit TOS 7 help", "\n".join(body))


def main():
    DOCS.mkdir(exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    apps = []
    tracked = set(subprocess.run(["git", "-C", str(ROOT), "ls-files", "apps/*/app.json"],
                                 capture_output=True, text=True).stdout.split())
    for d in sorted((ROOT / "apps").iterdir()):
        f = d / "app.json"
        if f"apps/{d.name}/app.json" not in tracked:
            continue  # only committed (published) apps
        m = json.loads(f.read_text(encoding="utf-8"))
        (DOCS / m["id"]).mkdir(exist_ok=True)
        (DOCS / m["id"] / "index.html").write_text(app_page(m), encoding="utf-8", newline="\n")
        apps.append(m)
    (DOCS / "privacy").mkdir(exist_ok=True)
    (DOCS / "privacy" / "index.html").write_text(
        page("Privacy Policy - PlainKit TOS 7 apps", md_to_html((ROOT / "PRIVACY.md").read_text(encoding="utf-8"))),
        encoding="utf-8", newline="\n")
    lis = "".join(f'<li><a href="{m["id"]}/">{html.escape(m["name"])}</a> - '
                  f'{html.escape(m["lang"]["en-us"]["descript"].split(". ")[0])}.</li>'
                  for m in sorted(apps, key=lambda m: m["name"].lower()))
    (DOCS / "index.html").write_text(page("PlainKit apps for TerraMaster TOS 7", (
        "<h1>PlainKit apps for TerraMaster TOS 7</h1>"
        "<p class=\"sub\">Help pages for open-source apps packaged for the TOS 7 App Center.</p>"
        f'<p><a href="privacy/">Privacy policy</a></p><ul>{lis}</ul>')), encoding="utf-8", newline="\n")
    print("docs pages:", len(apps))


if __name__ == "__main__":
    main()
