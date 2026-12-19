# UJCMS 13.3.1 for TOS 7: test report

Package: `plainkit-ujcms` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `dromara/ujcms:13.3.1`: UJCMS 13.3.1 community edition (https://github.com/dromara/ujcms, GPL-3.0), the image the
  project publishes.
- `mariadb:11.8.10-noble`: the database.
- `busybox:1.37.0-musl`: makes the passwords and keys and the login file on the first start.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The console was driven
with a real browser (Chromium through Playwright), because it encrypts the password in the browser before signing
in. The test script is `tools/ujcms_test.py`.

## Packaging notes

- Three containers, all running as `1000:1000` with all capabilities dropped and `no-new-privileges` (`CapEff` 0).
  The busybox and UJCMS containers have a read-only root file system. All keep running (no one-shot container).
  - `plainkit-ujcms-secrets` (busybox): on the first start it writes random database passwords to `secrets/` (600)
    and one file per setting to `keys/` (600): the database password, `ujcms.data-secret-key` (16 characters,
    encrypts stored phone numbers, mail addresses and service credentials), `ujcms.password-pepper`, `jwt.secret`,
    `captcha.secret`, `ujcms.download-secret` and the first admin password (`Uj-` and 20 hex characters). The image
    ships the same well-known data key and pepper in every install, the package replaces them per install. Files
    that exist are never rewritten (the data key and pepper must stay the same). It also writes
    `login/admin-password.txt` (644) when it is missing, then idles.
  - `plainkit-ujcms-db` (MariaDB 11.8, `MARIADB_*_FILE`), data in `db/`, not published on the NAS. Same time zone
    as the app (`Asia/Shanghai`, the image default).
  - `plainkit-ujcms` (port 8080 inside, 18207 on the NAS). `keys/` is mounted read-only at `/run/secrets`, which the
    image reads as a Spring config tree, so no secret is in the container settings. The upstream entrypoint copies
    the web files into `static/` on the first start (and only the console files after an image update).
    `UJCMS_INSTALL_AUTO=true` installs the empty database without the setup wizard: site 1 named 我的网站 with the
    site port 18207, the bundled theme with its sample content, and `admin` with the password from `keys/`.
- The bundled theme's footer settings default to the company name and the ICP and police filing numbers of the
  UJCMS developer, and the filing line loads an image from beian.gov.cn on every page. On the first start only, the
  package empties these four defaults in `static/themes/1/default/theme.manifest.json` (marker file
  `static/.plainkit-footer-cleared`), so the footer shows the site name and no filing line. The theme's template
  hides the line when the values are empty. Users enter their own values in the theme settings.
- Health check: the actuator health is UP and the install token file is gone (it is removed when the first
  install is done), so the app is not reported healthy while the install still runs.
- `JAVA_TOOL_OPTIONS=-Xmx512m -XX:+UseSerialGC`: without a limit the JVM takes a quarter of the NAS memory as heap.
- The image's class data sharing archive goes to `cds/` (about 120 MB, written when the app stops). Later starts
  take about 11 s instead of about 36 s.

## x86_64 results

| Check | Result |
|---|---|
| First start | all containers healthy after 40 to 45 s, install report all `[OK]`, `uid=1000` |
| Sign in with the login file | works, wrong password refused ("用户名或密码错误") |
| Without signing in | `/api/backend/...` answers 401, `/actuator/env` and `/WEB-INF/...` 404, the install API 401 |
| New article in News > 国内 with a title image (crop dialog), published | listed on the site, found by the site search (Lucene index in `static/WEB-INF/lucene`), image stored in `static/uploads/` and served |
| Password changed in the user menu ("密码已修改"), stop and start | healthy after 20 s, new password works, old one refused, article still there |
| Reinstall (down, then up with the same data) | healthy after 20 s, `keys/` unchanged, no second install, new password works, article and upload kept |
| Stop | 1 to 6 s, the first stop writes the class data archive (Java exits with 143 on SIGTERM, database and busybox with 0) |
| Footer and site address | footer "© 2021-2026 我的网站 版权所有", no filing line, no beian.gov.cn image, sitemap and JSON-LD use `http://localhost:18207` until the domain is set |
| Memory | app about 650 MB, database 140 MB, busybox under 1 MB |
| User and capabilities | uid 1000 and `CapEff` 0 in all three containers |
| Secrets in logs | none of the files in `keys/` and `secrets/` appears in any container log |
| Browsing the console (dashboard, articles, channels, comments, themes, site and global settings, users) and the site | no request to any other host, no HTTP error |
| Console language | 中文 and English in the user menu |

## aarch64 results

The arm64 images (`docker image inspect` reports arm64 for all three) were installed the same way under QEMU
user-mode emulation (binfmt). `uname -m` is aarch64 in all containers, all run as uid 1000.

MariaDB's entrypoint gives its temporary set-up server 30 s, too short under QEMU ("Unable to start server", a
known limit of emulated MariaDB, not of real ARM hardware). The empty database files were therefore created once
with the amd64 MariaDB image in `db/`, then all three containers were started with the arm64 images.

| Check | Result |
|---|---|
| First start | all healthy after 571 s under emulation (Java started in 294 s, the install finished about 70 s later), install report all `[OK]`, footer settings cleared |
| Sign in, wrong password | works (password check takes several seconds under emulation), refused |
| New article with a title image, published | listed on the site and found by the site search |
| Password changed in the user menu | "密码已修改", new password works, old one refused |
| Stop and start | healthy after 275 s, article and new password kept. Writing the class data archive on stop took longer than Docker's default 10 s under emulation, so the package sets `stop_grace_period: 1m` for the app |
| Memory (under emulation) | app 837 MB, database 244 MB |

The health check allows 300 s plus 40 retries of 15 s for the first start on a slow NAS.

## Known limits

- The login file keeps the first password. After a change in the console it is out of date (said in the app
  description).
- The site domain stays `localhost` until it is entered under Config > Site Settings > Domain. Page links are
  relative, so browsing works under any address, only full links (sitemap, JSON-LD) use the domain (said in the
  app description).
- The community edition shows menu items of the paid editions with a crown, they open an upgrade note.
- The Marketplace tab under Design > Themes contacts market.ujcms.com when it is opened (in the privacy note).
- The sample site's content and the theme are in Chinese.
