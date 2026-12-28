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
PAGES = "https://xietoutou.github.io/plainkit-tos7-apps"  # docs/ built by tools/make_docs.py
PRIVACY_URL = PAGES + "/privacy/"
# Review item P2: help must be a rendered page, not a source browsing page on a code-hosting site.
CODE_HOST = re.compile(r"https?://(www\.)?(github\.com|gitlab\.com|codeberg\.org|bitbucket\.org)/")
# Appended to every package's "important" text (review items G8 plain HTTP and C3/C5 privacy policy).
# Lang values must not contain ; # or double quotes.
NOTICE = {
    "en-us": "For a trusted local network: the web page uses plain HTTP, so for access from outside use the TOS reverse proxy with HTTPS or a VPN, and change any initial password after the first sign-in. Privacy policy:",
    "zh-cn": "仅适合在可信的局域网中使用：网页走明文 HTTP，从外网访问请通过 TOS 反向代理启用 HTTPS 或使用 VPN，首次登录后请修改初始密码。隐私政策：",
    "zh-hk": "僅適合在可信的區域網路中使用：網頁走明文 HTTP，從外網存取請透過 TOS 反向代理啟用 HTTPS 或使用 VPN，首次登入後請修改初始密碼。私隱政策：",
    "ko-kr": "신뢰할 수 있는 로컬 네트워크용입니다. 웹 페이지는 암호화되지 않은 HTTP를 사용하므로 외부에서 접속할 때는 TOS 역방향 프록시의 HTTPS 또는 VPN을 사용하고, 처음 로그인한 후 초기 비밀번호를 변경하세요. 개인정보 처리방침:",
    "ja-jp": "信頼できるローカルネットワーク向けです。Web ページは暗号化されない HTTP を使うため、外部からは TOS のリバースプロキシで HTTPS を使うか VPN 経由でアクセスし、初回サインイン後に初期パスワードを変更してください。プライバシーポリシー:",
    "de-de": "Für ein vertrauenswürdiges lokales Netzwerk gedacht: Die Webseite nutzt unverschlüsseltes HTTP. Für Zugriff von außen den TOS-Reverse-Proxy mit HTTPS oder ein VPN verwenden und das Startpasswort nach der ersten Anmeldung ändern. Datenschutzerklärung:",
    "fr-fr": "Prévu pour un réseau local de confiance : la page web utilise HTTP non chiffré. Pour un accès depuis l'extérieur, utilisez le proxy inverse TOS avec HTTPS ou un VPN, et changez le mot de passe initial après la première connexion. Politique de confidentialité :",
    "it-it": "Pensato per una rete locale fidata: la pagina web usa HTTP non cifrato. Per l'accesso dall'esterno usare il reverse proxy di TOS con HTTPS o una VPN, e cambiare la password iniziale dopo il primo accesso. Informativa sulla privacy:",
    "es-es": "Pensado para una red local de confianza: la página web usa HTTP sin cifrar. Para acceder desde fuera, use el proxy inverso de TOS con HTTPS o una VPN, y cambie la contraseña inicial tras el primer inicio de sesión. Política de privacidad:",
    "hu-hu": "Megbízható helyi hálózatra készült: a weboldal titkosítatlan HTTP-t használ. Külső eléréshez használja a TOS fordított proxyt HTTPS-sel vagy VPN-t, és az első bejelentkezés után módosítsa a kezdeti jelszót. Adatvédelmi irányelvek:",
    "pl-pl": "Przeznaczone do zaufanej sieci lokalnej: strona używa nieszyfrowanego HTTP. Do dostępu z zewnątrz użyj odwrotnego proxy TOS z HTTPS lub VPN, a po pierwszym logowaniu zmień hasło początkowe. Polityka prywatności:",
    "tr-tr": "Güvenilir bir yerel ağ için tasarlanmıştır: web sayfası şifresiz HTTP kullanır. Dışarıdan erişim için HTTPS ile TOS ters proxy'sini veya bir VPN kullanın ve ilk girişten sonra başlangıç parolasını değiştirin. Gizlilik politikası:",
    "ru-ru": "Предназначено для доверенной локальной сети: веб-страница работает по незашифрованному HTTP. Для доступа извне используйте обратный прокси TOS с HTTPS или VPN и смените начальный пароль после первого входа. Политика конфиденциальности:",
    "pt-pt": "Destinado a uma rede local de confiança: a página web usa HTTP sem encriptação. Para acesso a partir do exterior, use o proxy inverso do TOS com HTTPS ou uma VPN, e altere a palavra-passe inicial após o primeiro início de sessão. Política de privacidade:",
    "cs-cz": "Určeno pro důvěryhodnou místní síť: webová stránka používá nešifrované HTTP. Pro přístup zvenčí použijte reverzní proxy TOS s HTTPS nebo VPN a po prvním přihlášení změňte počáteční heslo. Zásady ochrany osobních údajů:",
    "da-dk": "Beregnet til et betroet lokalt netværk: websiden bruger ukrypteret HTTP. Brug TOS' reverse proxy med HTTPS eller en VPN ved adgang udefra, og skift startadgangskoden efter første login. Privatlivspolitik:",
    "nl-nl": "Bedoeld voor een vertrouwd lokaal netwerk: de webpagina gebruikt onversleuteld HTTP. Gebruik voor toegang van buitenaf de TOS-reverse-proxy met HTTPS of een VPN, en wijzig het beginwachtwoord na de eerste aanmelding. Privacybeleid:",
    "nb-no": "Beregnet for et klarert lokalt nettverk: nettsiden bruker ukryptert HTTP. Bruk TOS sin omvendte proxy med HTTPS eller et VPN for tilgang utenfra, og endre startpassordet etter første pålogging. Personvernerklæring:",
    "sv-se": "Avsett för ett betrott lokalt nätverk: webbsidan använder okrypterad HTTP. Använd TOS omvända proxy med HTTPS eller ett VPN för åtkomst utifrån, och byt startlösenordet efter första inloggningen. Integritetspolicy:",
    "el-gr": "Προορίζεται για αξιόπιστο τοπικό δίκτυο: η ιστοσελίδα χρησιμοποιεί μη κρυπτογραφημένο HTTP. Για πρόσβαση από έξω χρησιμοποιήστε τον αντίστροφο διακομιστή μεσολάβησης του TOS με HTTPS ή VPN και αλλάξτε τον αρχικό κωδικό μετά την πρώτη σύνδεση. Πολιτική απορρήτου:",
    "ro-ro": "Destinat unei rețele locale de încredere: pagina web folosește HTTP necriptat. Pentru acces din exterior folosiți proxy-ul invers TOS cu HTTPS sau un VPN și schimbați parola inițială după prima autentificare. Politica de confidențialitate:",
    "th-th": "เหมาะสำหรับเครือข่ายภายในที่เชื่อถือได้ หน้าเว็บใช้ HTTP แบบไม่เข้ารหัส หากเข้าใช้งานจากภายนอกให้ใช้ reverse proxy ของ TOS ที่เปิด HTTPS หรือใช้ VPN และเปลี่ยนรหัสผ่านเริ่มต้นหลังเข้าสู่ระบบครั้งแรก นโยบายความเป็นส่วนตัว:",
    "vi-vn": "Dành cho mạng nội bộ tin cậy: trang web dùng HTTP không mã hóa. Khi truy cập từ bên ngoài, hãy dùng reverse proxy của TOS với HTTPS hoặc VPN, và đổi mật khẩu ban đầu sau lần đăng nhập đầu tiên. Chính sách quyền riêng tư:",
    "id-id": "Ditujukan untuk jaringan lokal tepercaya: halaman web memakai HTTP tanpa enkripsi. Untuk akses dari luar, gunakan reverse proxy TOS dengan HTTPS atau VPN, dan ganti kata sandi awal setelah masuk pertama kali. Kebijakan privasi:",
    "ar-sa": "مخصص لشبكة محلية موثوقة: تستخدم صفحة الويب بروتوكول HTTP غير المشفر. للوصول من الخارج استخدم الوكيل العكسي في TOS مع HTTPS أو شبكة VPN، وغيّر كلمة المرور الأولية بعد أول تسجيل دخول. سياسة الخصوصية:",
    "he-il": "מיועד לרשת מקומית מהימנה: דף האינטרנט משתמש ב-HTTP לא מוצפן. לגישה מבחוץ השתמשו ב-reverse proxy של TOS עם HTTPS או ב-VPN, והחליפו את הסיסמה הראשונית לאחר הכניסה הראשונה. מדיניות פרטיות:",
}
RESERVED_PORTS = {22, 80, 443, 445, 3306, 5050, 5432, 6379, 8181, 8443}
assert set(NOTICE) == set(LANGS) and not any(re.search(r'[;#"]', v) for v in NOTICE.values())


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
        imp = (imp + " " if imp else "") + f"{NOTICE[tag]} {PRIVACY_URL} Support / feedback: {SUPPORT}"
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
        "path": f"{meta.get('scheme', 'http')}://${{ip}}:{meta['port']}",
        "exec": True,
        "open_path": True,
        "help": f"{PAGES}/{app_id}/" if CODE_HOST.match(meta["help"]) else meta["help"],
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
    privacy_note = (meta["privacy_note"].strip() + "\n") if meta.get("privacy_note") else ""
    extra_rows = "".join(f"| Network: Port `{e['port']}` | {e['why']} |\n" for e in meta.get("extra_ports", []))
    rs = meta.get("root_start")
    user_row = (f"| User: `1000:1000` (non-root); `{rs['service']}` starts as root only to {rs['why']}, then switches "
                f"to `1000:1000` (capabilities SETUID and SETGID only, no-new-privileges) | Isolated service execution |"
                if rs else "| User: `1000:1000` (non-root) | Isolated service execution |")
    if meta.get("original"):
        intro = (f"[{meta['name']}]({meta['upstream_repo']}) is an original app written by {PUBLISHER} for the TOS 7 App Center.\n"
                 f"Source code: {meta['upstream_repo']} ({meta['upstream_license']} license). Images: {images} (Docker Hub, built from that source).\n"
                 f"{icon_note}")
        lic = (f"- Application: {meta['name']}, {meta['upstream_license']} license, written by {PUBLISHER}, source code and Dockerfile at {meta['upstream_repo']}.")
    else:
        intro = (f"Docker app package of [{meta['name']}]({meta['upstream_repo']}) for the TOS 7 App Center.\n"
                 f"Upstream project: {meta['upstream_repo']} ({meta['upstream_license']} license). Images: {images} (Docker Hub).\n"
                 f"This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);\n"
                 f"the application itself is the unmodified upstream image. {icon_note}")
        lic = (f"- Application: {meta['upstream_name'] if meta.get('upstream_name') else meta['name']}, {meta['upstream_license']} license, source code at {meta['upstream_repo']}.\n"
               f"  The upstream copyright and license notices are kept unchanged inside the upstream images.")
    return f"""# {meta['name']} for TerraMaster TOS 7

{intro}

Packaged by {PUBLISHER}. Support and feedback: {SUPPORT}

## License and source

{lic}
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `{port}` | Web UI access (container port mapped to host port {port}) |
{extra_rows}{fs_row}
{user_row}
| Shared Folder: None | No user data access required |

## Runtime files

{runtime}

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
{privacy_note}Retention, deletion, your rights and security measures: [Privacy Policy]({PRIVACY_URL}).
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
    assert doc["x-app-meta"]["web"].get("protocol", "http") == meta.get("scheme", "http"), "scheme mismatch"
    assert meta["id"] in doc["services"], "main service must be named after the app id"
    for name, svc in doc["services"].items():
        img = svc["image"]
        assert ":" in img.split("/")[-1] and not img.endswith(":latest"), f"{name}: pin the image tag"
        assert "/" not in img.split("/")[0] or img.count("/") == 1 or img.startswith("docker.io"), f"{name}: Docker Hub only"
        assert svc.get("healthcheck"), f"{name}: healthcheck required"
        u = str(svc.get("user", ""))
        rs = meta.get("root_start")
        if rs and name == rs["service"]:
            # Documented exception: the container starts as root only to add uid 1000 to /etc/passwd
            # (the ssh client needs it), then switches to 1000:1000 with su. Only SETUID and SETGID.
            assert not u and sorted(svc.get("cap_add", [])) == ["SETGID", "SETUID"], f"{name}: root_start shape"
            assert "ALL" in svc.get("cap_drop", []) and "no-new-privileges:true" in svc.get("security_opt", [])
            assert "exec su " in str(svc.get("entrypoint", "")), f"{name}: root_start must switch user"
        else:
            assert u and not u.startswith("0") and u != "root", f"{name}: non-root user required"
            assert not svc.get("cap_add"), f"{name}: no added capabilities"
        assert not svc.get("privileged") and svc.get("network_mode") != "host"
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
