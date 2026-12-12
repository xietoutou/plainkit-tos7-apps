# SolidInvoice 3.1.4 for TOS 7: test report

Package: `plainkit-solidinvoice` (x86_64 and aarch64: `solidinvoice/solidinvoice:3.1.4`, the project's own image, is
published for both on Docker Hub). The image is used unmodified (MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- The image is one static binary (FrankenPHP/Caddy with SolidInvoice built in), started with
  `run --disable-https`. It runs as `user: 1000:1000` with a read-only root filesystem, all capabilities dropped and
  `no-new-privileges` (port 8765 as 18137).
- Writable places:
  - `/etc/solidinvoice` (volume `data`): the settings, kept encrypted as Symfony secrets with their key, the SQLite
    database in `db`, the OAuth keys and Caddy's data.
  - `HOME=/cache` (volume `cache`): the binary unpacks the program there (about 340 MB). With HOME on the tmpfs
    `/tmp` this cost about 1 GB of memory. `TMPDIR` is not used for this.
  - `/tmp` (tmpfs): Caddy's autosave config and PHP sessions.
- Without settings, upstream shows a web installer to the first visitor. Here the first start (no
  `SOLIDINVOICE_INSTALLED` secret) runs the built-in non-interactive installer instead:
  `solidinvoice:install --database-driver=pdo_sqlite ... --disable-telemetry`.
  - The admin `admin@example.com` gets a random 20-character password, written to `login/admin-password.txt`
    (mode 644, readable with File Manager).
  - The private key of the secrets vault is set to mode 600.
- Host names: with an application URL set, SolidInvoice answers 404 for every other host
  (`HostRoutingListener`). Users open the app by the NAS IP or name, which is not known at install time. The installer
  is given `http://localhost`, and right after that the secret `SOLIDINVOICE_APPLICATION_URL` is set to empty, which
  upstream treats as "accept any host" (`CompanyDomainResolver`).
- Password reset: a file `reset-admin-password` in the login folder makes the next start do the following.
  - The password is hashed with the app's own `security:hash-password` and stored with `dbal:run-sql` for the user
    with the e-mail in the file, or for the first user if that e-mail no longer exists.
  - Two-factor login for that account is turned off (TOTP secret, e-mail codes and backup codes cleared), the account
    is enabled, and its trusted devices are invalidated.
  - The file is removed.
- Telemetry is off (`SOLIDINVOICE_ENABLE_TELEMETRY` = 0).
- Outbound connections: the pages load the font Inter from Google Fonts. Without internet the browser falls back to
  a local font.

## Results

- Fresh install: healthy in 20 s. The log shows the installer steps and `PlainKit: installed SolidInvoice with the
  admin admin@example.com and the password from login/admin-password.txt`. The container runs as uid 1000, and
  writing to `/usr/local/bin` fails with "Read-only file system".
- Over plain HTTP from another machine (`isSecureContext` false), and with any Host header:
  - Login with the file password works.
  - The onboarding wizard works: company "Riverside Design Studio" with USD, first client, first invoice of
    USD 1,250.
  - The invoice view, the invoice list and the dashboard work.
  - The invoice PDF downloads (200, `application/pdf`, 64 KB).
  - No console errors.
- Without signing in:
  - `/`, `/dashboard`, `/clients`, `/invoices`, `/select-company`, and the invoice view and its PDF redirect to
    `/login`.
  - `/api`, `/api/clients` and `/api/invoices` answer 401.
  - `/install` redirects to `/`. `/register`, `/company/create`, `/_profiler` and `/metrics` answer 404.
  - `/health` answers "OK".
  - The public metadata `/api/docs`, `/.well-known/oauth-authorization-server` and `/.well-known/mcp/server-card.json`
    answer as upstream intends.
  - OAuth client registration refuses non-HTTPS redirect URIs.
- Password change (Profile, Change password): "Your password has been changed.". The old password is refused and
  the new one works.
- Reset file:
  - Log `PlainKit: the password was reset to the one in login/admin-password.txt`, and the file is removed.
  - The database shows the account enabled, with no TOTP secret and `trusted_version` raised.
  - The file password works and the changed one is refused.
- Reinstall (container removed and created again with the same data): no new install. Data kept: 1 company,
  1 client, 1 invoice.
- Memory: about 480 MB resident in the two processes (web server and messenger worker), plus file cache.
  - `data` is about 0.9 MB.
  - `cache` is about 340 MB.

Screenshots (1366x860): `01-dashboard.png`, `02-invoice.png` (invoice view), `03-invoices.png` (invoice list).
