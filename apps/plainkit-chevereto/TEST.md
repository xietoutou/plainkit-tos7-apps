# Chevereto 4.5.9 for TOS 7: test report

Package: `plainkit-chevereto` (x86_64 and aarch64: `chevereto/chevereto:4.5.9` and `mariadb:11.8.10-noble` are
published for both on Docker Hub). The application image is the official Chevereto image (Free edition, AGPL-3.0),
unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers, all with `user: 1000:1000` and `no-new-privileges`: `-init` (the Chevereto image; writes a random
  database password, MariaDB root password, encryption key and the first password of the account `admin`, owner-only,
  plus `login/admin-password.txt`, mode 644, readable with File Manager; then copies the image's `content` folder into
  the data folder), `-db` (MariaDB 11.8), Chevereto (Apache with PHP, port 8080 as 18131) and `-cron` (the Chevereto
  image running `app/bin/legacy -C cron` every minute, as upstream asks for). `-init`, Chevereto and `-cron` have a
  read-only root filesystem and all capabilities dropped.
- Why the content folder is copied: Chevereto writes into `content` (logo, home cover, profile pictures, pages) and
  refuses to install if it cannot, but the image's copy is owned by www-data. On every start `-init` copies the
  program files (`content/legacy`, `.htaccess`) so they follow the image version, and copies `content/images` and
  `content/pages` without overwriting what is already there, so the user's files are kept.
- Address: `CHEVERETO_HOSTNAME` is not set. Chevereto then takes the host from the request, and its links (viewer
  pages, direct links, embed codes) carry the host and port from the browser, so the app works with any address of
  the NAS. `CHEVERETO_HTTPS=0`.
- Start script of the main container: reads the database password and encryption key from the secrets folder and
  waits until MariaDB answers (after a reboot Docker starts all containers at once, `-cron` waits the same way). On the
  first start it runs `app/bin/legacy -C install -u admin -e admin@chevereto.local -x <password>`, then sets the
  website to private (`setting-update -k website_privacy_mode -v private`), and sets two settings the CLI does not
  reach directly in the database: silent notices on (otherwise a pop-up about the missing mail server opens on every
  page) and file naming "original + random" (`upload_filenaming=mixed`, so direct links cannot be guessed). Later starts
  run `database-migrate` for the image version. Then the image's own entrypoint starts Apache.
- Sign-up and guest uploads stay off (upstream defaults, checked in the database: `enable_signups=0`,
  `guest_uploads=0`). The update check, update download and news check are turned off with
  `CHEVERETO_ENABLE_UPDATE_CHECK=0`, `CHEVERETO_ENABLE_UPDATE_HTTP=0`, `CHEVERETO_ENABLE_UPDATE_CLI=0` and
  `CHEVERETO_ENABLE_NEWS_CHECK=0`.
- Password reset: if a file named `reset-admin-password` exists in the `login` folder, the start script runs
  `password-reset -u admin` with the password from the secrets folder, then deletes the marker. The command prints the
  password, so its output is replaced by one line in the log.
- Healthchecks: `curl /login` for Chevereto, the MariaDB `healthcheck.sh`, the secret files and the content copy for
  `-init`, the install marker for `-cron`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install: all four containers healthy after about 30 seconds, "[OK] Chevereto has been installed". The dashboard shows "Chevereto Free edition 4.5.9" and "Cron last ran" with the time of the `-cron` container |
| Sign-in | from the LAN IP: `admin` with the password file opens the profile. A wrong password is refused ("Wrong Username/Email password combination"). `window.isSecureContext` is false and nothing in the tested pages needed it |
| Anonymous access | `/`, `/explore`, `/image/<id>`, `/dashboard`, `/admin` and search redirect to `/login` (private website). Direct links to image files answer 200, as the description says |
| Upload | six JPEG pictures uploaded together through the web page with the tags "landscape, nas": stored with a thumbnail and a medium copy (18 files), file names with a random part (for example `01-sunset-over-hills5456ffaf1cd85e63.jpg`). The embed codes use `http://<LAN IP>:18131/...` |
| Albums | album "Landscapes" created, the six pictures moved into it with the bulk action, album page and viewer work (screenshots 01 and 02) |
| Second user | `lena` created in Dashboard > Users > Create user (role User). She signs in, uploads a picture and sees her own profile. `/dashboard` answers 404 for her. On the admin's picture she only gets download and share. Deleting the admin's picture through `/json` with her session is refused ("Invalid content owner request"), the picture stays |
| Password change | through Settings > Password with the current password: the new one signs in, the old one is refused |
| Password reset | `login/reset-admin-password` created and all containers restarted: "password of admin set back to the one in login/admin-password.txt", the marker is deleted, the file password signs in, the changed one is refused |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds, "Chevereto is already updated", users, album and files unchanged, the site is not installed again |
| Reboot order | MariaDB stopped, Chevereto and `-cron` restarted, MariaDB started 20 seconds later: both wait, then "Chevereto is already updated" and healthy, no database errors in the logs. (Before the wait was added, a WSL restart showed one "Connection refused" in each log, then the app worked.) |
| Memory | about 60 MB for Chevereto, 135 MB for MariaDB, 2 MB each for `-init` and `-cron` at rest. Image size: 1.18 GB for `chevereto/chevereto` (406 MB compressed), 337 MB for `mariadb` |
| Logs | no PHP errors. Apache notes that it has no `ServerName` (harmless) |
| Outbound requests | browser: none on the profile, upload, album, viewer, explore and users pages. Dashboard home: when the news list is empty, upstream's dashboard downloads `https://blog.chevereto.com/feed.json` once (this does not follow the news-check switch), and the browser then loads the news pictures from `blog.chevereto.com` each time the Dashboard home is shown. Said in the description. The share buttons open the chosen site only when clicked |

## Notes for users

- The website is private. Dashboard > Settings > Website changes that.
- No mail server is configured: the forgot-password link and e-mail notifications do not work until one is set in
  Dashboard > Settings > Email.
- Back up `DockerAppData/plainkit-chevereto`: `images` (uploaded files), `db` (database), `content` (logo, cover,
  profile pictures).
