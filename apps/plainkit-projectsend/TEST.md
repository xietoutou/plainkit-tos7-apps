# ProjectSend 2.10.0 for TOS 7: test report

Package: `plainkit-projectsend` (x86_64 and aarch64: `projectsend/projectsend:2.10.0`, the project's own image, is
published for both on Docker Hub). The image is used unmodified (GPL-2.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- The image (Alpine, Laravel) runs supervisord as root: nginx on port 80, php-fpm, three queue workers and the
  scheduler, the PHP programs through su-exec. Here everything runs as `user: 1000:1000` with a read-only root
  filesystem, all capabilities dropped and `no-new-privileges`:
  - The same six programs are started from a supervisord configuration written to `/tmp`, without su-exec.
  - nginx runs from a copy of its configuration in `/tmp/nginx` with port 8080 (published as 18138), the pid file in
    `/run/nginx` and its temp and log paths on tmpfs.
  - `bootstrap/cache` is a tmpfs. Laravel rebuilds it.
- Settings come from environment variables instead of the image's `.env`: production mode, debug off, SQLite,
  database sessions, cache and queue, logs to stderr.
- Writable places:
  - `/var/www/html/storage` (volume `storage`): the SQLite database, the uploaded files (`app/files`), public assets
    (`app/public`), the framework caches and the app key.
  - `/login` (volume `login`): the first password and the reset file.
  - `/tmp`, `/run`, nginx temp and log folders, `bootstrap/cache` (tmpfs).
- APP_KEY: upstream writes it into `.env`. Here the first start creates a random key in `storage/app-key` (mode 600)
  and exports it on every start, so sessions and encrypted settings survive a reinstall.
- `public/storage` cannot be a symlink on the read-only program folder, so nginx serves `/storage/` from
  `storage/app/public` (alias with trailing slashes on both sides). The database and the key are outside that folder.
- First start, instead of the web setup screen:
  - `projectsend:update` runs the migrations, `projectsend:seed-settings` the default settings.
  - `projectsend:admin --if-none` creates the administrator `admin@example.com` with a random 20-character password,
    written to `login/admin-password.txt` (mode 644, readable with File Manager). It does nothing when an
    administrator exists, so later starts keep the user's password.
- Password reset: a file `reset-admin-password` in the login folder makes the next start do the following.
  - A small PHP script booted with the app sets the password, hashed with the app's own `Hash::make`, for the
    administrator with the e-mail in the file, or for the oldest administrator if that e-mail is gone.
  - The account is enabled again (`active`, `deleted_at`, `expires_at`), its two-factor secret and recovery codes are
    cleared, its sessions are deleted and the cache (which holds the login rate limit) is flushed.
  - The file is removed.
- Outbound connections (all upstream behaviour, kept as is):
  - When a password is set, it is checked against Have I Been Pwned with the k-anonymity range API (only the first 5
    characters of the SHA-1 hash are sent). This can be turned off in the settings.
  - The scheduler asks the GitHub API for the latest release and fetches the ProjectSend news feed once a day.
    Updates are only shown, the program folder is read-only and updates come with a new package.
  - The pages load nothing from other hosts (no requests outside the app were seen in the browser).

## Results

- Fresh install: healthy in about 10 s. The log shows the migrations and `Administrator admin@example.com created`,
  and the expected note that `public/storage` could not be linked (served by nginx instead). The container runs as
  uid 1000 (`www-data`), and all six programs stay running.
- Over plain HTTP from another machine (`isSecureContext` false):
  - Login with the file password lands on the "Getting started" page.
  - A client "Northwind Bakery" was created ("Client created.").
  - A text file was uploaded and shared with that client on the Sharing tab. The file list shows "Shared with 1".
  - Signed in as the client: the dashboard shows "Files shared with you 1" with the file, and its download answers 200
    with `Content-Disposition: attachment; filename="menu-proofs.txt"` and the right content. The file list then shows
    "1 downloads".
  - As the client, `/clients`, `/users` and the administrator's file page redirect to the client dashboard.
  - No console errors.
- Without signing in:
  - `/`, `/dashboard`, `/files`, `/files/1`, `/files/1/download` and `/api` redirect to `/login`. `POST /mcp`
    redirects to `/login` too.
  - `/setup` redirects to `/` (and from there to the login). `/register` answers 404, because client self-registration
    is off by default. `/install`, `/password/reset` and `/admin` answer 404.
  - `/storage/` answers 403, `/storage/database.sqlite` and `/storage/app-key` answer 404, `/.env` answers 403.
  - `/up` (health) answers 200.
  - OAuth client registration for MCP connectors (`/oauth/mcp/register`) and its metadata answer as upstream
    intends. A registered client still needs a signed-in user to approve it.
- Password change (Settings, Password): the new password works, the old one is refused.
- Reset file: log `PlainKit: the password of admin@example.com was reset to the one in login/admin-password.txt`, the
  file is removed, the file password works and the changed one is refused.
- Reinstall (container removed and created again with the same data): no new install. Data kept: the client, the
  file, its sharing and its download count.
- Memory: about 225 MB (nginx, php-fpm, three queue workers and the scheduler). `storage` is about 0.6 MB after
  install. The image is about 260 MB.

Screenshots (1366x860): `01-files.png` (file list), `02-sharing.png` (Sharing tab of a file), `03-client.png`
(client dashboard).
