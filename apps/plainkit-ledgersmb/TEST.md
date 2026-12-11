# LedgerSMB 1.13.9 for TOS 7: test report

Package: `plainkit-ledgersmb` (x86_64 and aarch64). Images: `ledgersmb/ledgersmb:1.13.9` (the upstream project's
official multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25` and `alpine:3.25.0` (Docker
official images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all `user: 1000:1000`; the secrets and app containers have a read-only root filesystem, all
  capabilities dropped and `no-new-privileges`:
  - `plainkit-ledgersmb-secrets` (alpine): on the first start writes a random password for the PostgreSQL
    administrator to `login/postgres-password.txt` (mode 644, readable with File Manager). Then it idles.
  - `plainkit-ledgersmb-db` (postgres): superuser `postgres` with `POSTGRES_PASSWORD_FILE` from `login/`. The port
    is not published.
  - `plainkit-ledgersmb`: the image's `/init` (s6-overlay, starts nginx and starman as root) is replaced by the
    image's own `/usr/local/bin/start.sh`, which writes `ledgersmb.yaml` from the environment and runs the
    starman application server on port 5762 as uid 1000. Starman serves the static UI files itself, so nginx is
    not needed. `/tmp`, `/srv/ledgersmb/local/conf` (the generated configuration, rewritten on every start) and
    `/srv/ledgersmb/lsmb_templates` (template cache) are tmpfs. 3 workers instead of the default 5 (memory).
    Healthcheck: a TCP connect to 127.0.0.1:5762 with the image's Perl.
- First run. LedgerSMB keeps everything in PostgreSQL: each company is a database, each LedgerSMB user is a
  PostgreSQL role, and permissions are PostgreSQL role memberships; templates and attached files are also stored in
  the database. A company and its first user can only be created in `setup.pl` with PostgreSQL administrator
  credentials (`ledgersmb-admin` cannot create users yet: "user* Command yet to be implemented"). The package
  therefore does not pre-create a company: the description tells the owner to open `/setup.pl`, sign in as
  `postgres` with the password from `login/postgres-password.txt` and create the company and the first user.
  Without that password nobody on the network can use `setup.pl`.
- E-mail: unchanged upstream default `LSMB_MAIL_SMTPHOST=__CONTAINER_GATEWAY__` (port 25 on the Docker gateway,
  here 172.19.0.1); the description says so.
- Image size 0.91 GB (upstream). Memory after the tests: app about 458 MB (3 preloaded workers), database about
  22 MB, secrets about 1 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all containers healthy about 10 seconds after the database; `id` in the app container is `uid=1000 gid=1000`; writing to `/srv/ledgersmb` and `/etc` fails (read-only). Only port 5762 listens (plus Docker's internal DNS on 127.0.0.11) |
| Exposed files | `/ledgersmb.conf`, `/local/conf/ledgersmb.yaml`, `/lib/LedgerSMB.pm`, `/doc/` answer 404; only `setup.pl`, `login.pl` and the UI assets are served |
| setup.pl | with a wrong postgres password: "Could not connect to database ... password authentication failed for user postgres". With the generated password: Create "acme", country United States, chart General.xml, templates "demo", user `admin` with Full Permissions: "Database Operation Complete ... LedgerSMB may now be used", Users 1 (screenshot 02) |
| Sign-in | `login.pl` with a wrong password: "Access denied: Bad username or password"; `admin` / company `acme` opens the full menu (screenshot 01 is the sign-in page) |
| Journal | General Journal > Journal Entry: GJ-001 "Owner capital contribution", 1060 Checking Account debit 10000 / 3350 Common Shares credit 10000, Update, Save: status SAVED (screenshot 03). GJ-002 "December office rent" 5760 Rent 1200 / 1060 1200: Save, Post: approved in the database |
| Reports | Trial Balance (all transactions): 1060 ending 8800.00, 3350 10000.00, 5760 1200.00, totals 11200.00 / 11200.00 (screenshot 04). PDF (31 KB) and XLSX (6 KB) downloads work |
| Second user | HR > Employees > Add Employee "Anan Viewer", User tab: username `anan` with a password, only the default role "base user" (screenshot 05). Anan signs in and sees only Preferences, New Window and Logout. In PostgreSQL his role is only in `lsmb_acme__base_user`, and `select`/`insert` on table `gl` as `anan` fail with "permission denied for table gl" (as `admin` they work) |
| Uninstall + reinstall (data kept) | all containers healthy again; GJ-001 (unapproved) and GJ-002 (approved) are still there; `admin` and `anan` sign in with the same passwords |
| Logs | besides the access log: the upstream warning "The use of XML configuration is deprecated" at start, and Perl warnings "Use of uninitialized value in string ne at Starman/Server.pm line 305/348" on some requests (starman is normally behind nginx; the requests are answered normally) |
| Outbound requests | none while browsing setup, journal, reports and HR. E-mail only when a document is sent by e-mail (see above) |

## Notes for users and reviewers

- The description (`important`) explains the first-run steps in `setup.pl` (postgres + password file, company
  database name, chart of accounts, templates, first user with Full Permissions, all fields required), signing
  in at `login.pl` with user, password and company, adding people under HR > Employees with the User tab, keeping
  the postgres password private, and the e-mail default.
- Data: `DockerAppData/plainkit-ledgersmb` (`db`, `login`). Everything, including attachments and templates, is
  in the PostgreSQL database.
- License: GPL-2.0 (`LICENSE`, README "License: GPLv2").
- Icon: the upstream `UI/faviconHiRes.svg`, unchanged (14 elements, 7.6 KB).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
