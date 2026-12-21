# django-ca 3.2.0 for TOS 7: test report

Package: `plainkit-django-ca` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`mathiasertl/django-ca:3.2.0-alpine` (the project's own image, published for amd64 only) and
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (django-ca: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started. django-ca
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All names,
addresses and keys in the tests and screenshots were made up for this test.

## Packaging notes

- Three containers, all `1000:1000` (the image's own user is 9000), read-only root file system, all capabilities
  dropped, `no-new-privileges`, `/tmp` on tmpfs:
  - `plainkit-django-ca-init` (django-ca image) writes the settings, the secret key and the login file, runs the
    database migrations, copies the static files to `static/`, creates the root CA on the first start and sets the
    superuser, then idles.
  - `plainkit-django-ca` (django-ca image) runs gunicorn on port 8000 inside the app network only.
  - `plainkit-django-ca-web` (nginx) on 18220, the only published port: static files from `static/` (read-only), `/`
    to `/admin/`, everything else to the app, plus the security headers upstream sets in its own nginx.
- Settings: upstream's image only reads `conf/` (SQLite in `/var/lib/django-ca`). Each django-ca container writes
  `/tmp/pk/90-plainkit.yaml` at its start and `DJANGO_CA_SETTINGS=conf/:/tmp/pk` adds it: the secret key file, any
  host name, session and CSRF cookies without the Secure flag (plain HTTP on the LAN), UTC, no Celery. Values in
  plain environment variables are read as strings by upstream (a `false` would count as true), so YAML is used.
- gunicorn runs one process with 4 threads, because without a shared cache django-ca needs a single process
  (upstream's own system check warns otherwise). Upstream's start script is not used: its tasks (key, migrations,
  static files) are done by the helper.
- CAs cannot be created in upstream's web pages. The helper creates "Home Root CA" (EC P-384, 10 years, path length
  1, no CRL or OCSP host name) when there is no CA yet.
- Superuser: written from `login/admin-password.txt` (644, Username `admin`, random password) when the file changes.
  Django ends the sessions of an account whose password changed.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all three containers healthy, init about 20 s on the first start (migrations, root CA), uid 1000, CapEff 0, NoNewPrivs 1. `data/`, `certs/` and `secrets/` are owner-only | PASS |
| `/` leads to `/admin/`. Sign-in with the login file works, a wrong password is refused | PASS |
| Anonymous: every admin page and every download link redirects to sign-in. The REST API is off (404), ACME needs a CA with ACME turned on (401). The CA certificate and CRL addresses answer without sign-in, as for any CA | PASS |
| Home Root CA created once, still the only CA after restarts and recreating the containers | PASS |
| Certificates issued in the web pages from pasted CSRs (EC and RSA keys) with DNS names and an IP address: `openssl verify` against the downloaded CA certificate is OK, SAN and extended key usage as set, the certificate matches the device key | PASS |
| Downloads as PEM, DER and bundle for certificates and for the CA | PASS |
| Revoked a certificate in the web pages: listed as revoked, included in a new CRL with the reason | PASS |
| Restart: healthy again after 10 s, sign-in kept | PASS |
| Password changed in the file, restart: the new password works, the old one is refused and the session from before is signed out | PASS |
| A different name in the file: that superuser is created, the first one stays | PASS |
| Invalid login file (password too short): the helper stops with the message, the app keeps running with the last account. With the file fixed it is healthy again | PASS |
| No password or secret key in the container logs | PASS |
| `docker kill` then start: healthy after 4 s. Compose down and up: healthy after 5 s, CA and certificates there. `docker stop` 0.9 s (app), 0.6 s (web), 0.3 s (helper), exit 0 | PASS |
| No connections from the containers during a 60 s watch | PASS |
| Browser: every request goes to the django-ca host only | PASS |
| Memory: django-ca about 100 MB, nginx and helper under 3 MB each. Images: 175 MB and 61 MB | PASS |
