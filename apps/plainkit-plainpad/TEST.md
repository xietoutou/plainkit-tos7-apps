# Plainpad 1.2.0 for TOS 7: test report

Package: `plainkit-plainpad` (x86_64 and aarch64: `alextselegidis/plainpad:1.2.0`, the upstream author's image, is
published for both on Docker Hub). The image is used unmodified (GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container with `user: 1000:1000`, a read-only root filesystem, all capabilities dropped and
  `no-new-privileges` (port 8080 as 18136). The image's own start script writes a `.env` file into the program
  folder, waits for a MySQL server, seeds the admin `admin@example.org` with the password `12345678` and runs Apache
  on port 80 as root.
- Here the program folder stays read-only. The settings come from environment variables (Laravel reads them when
  there is no `.env` file). Without `.env` the web installer `public/setup.php` would be open, so Apache denies it.
- Database: SQLite in `data/plainpad.sqlite` (the image includes `pdo_sqlite`), so no second container is needed.
  Migrations run on every start ("Nothing to migrate" after the first).
- Laravel's storage folder (logs, cache, the update log) is its own volume at the program's `storage` path. The
  updater writes its log there by a fixed path, so `LARAVEL_STORAGE_PATH` alone is not enough.
- `APP_KEY` is created once with 32 random bytes and kept in `data/app-key` (mode 600). Plainpad uses it to encrypt
  the notes of users who switch on "Encrypt", so it must survive reinstalls and is part of the backup advice.
- First start: the upstream seeder still creates `admin@example.org` with `12345678`. The start script then gives
  that account a random password, written to `login/admin-password.txt` (mode 644, readable with File Manager). The
  same check runs on every start: if that account's password is `12345678` again, it is replaced again.
- A file `reset-admin-password` in the login folder makes the next start set the password back to the one in the
  file and sign out that account's sessions. It uses the account with the e-mail in the file, or the oldest admin if
  the e-mail was changed.
- The admin's update check is pointed at `http://127.0.0.1:9`, so it makes no outbound request and reports "no
  updates". Updates come with a new package, and the program folder is read-only anyway.
- Outbound connections: the page loads the font Roboto Mono from Google Fonts (upstream `index.html`). Without
  internet the browser falls back to a local monospace font. Nothing else is loaded from other hosts.

## Results

- Fresh install: healthy in 10 s. Log `PlainKit: the admin admin@example.org got the password from
  login/admin-password.txt`. Data: `data` (app-key, plainpad.sqlite), `storage`, `login`. The container runs as
  uid 1000, and writing to the program folder fails with "Read-only file system".
- Over plain HTTP from another machine (`isSecureContext` false): login with the file password works, and the seeded
  password `12345678` is refused. Creating three notes, editing, the sync button, opening a note, Profile, Users and
  Settings all work without console errors.
- Notes are kept in the browser and synced every minute or with the sync button. After syncing, the three notes are
  in the database.
- Without signing in:
  - `/setup.php` answers 403. `/.env`, `/storage/logs/...` and `/index.php` answer 404.
  - `GET /api.php/v1` returns `[]`.
  - `notes`, `users`, `users/<id>` and `settings` answer 401.
  - `POST /api.php/v1` (install, `migrate:fresh`) answers 401 because tables exist.
- Login rate limit: after 5 attempts per account and address within 15 minutes, `POST sessions` answers 429.
- Encryption: after the admin set Encrypt to Yes, titles and contents in the database are ciphertext (`eyJpdiI6...`).
  After a reinstall the API returns the three titles in clear text, so the key from `data/app-key` was kept.
- Password change:
  - Without the current password the change is refused with 422 "The current password is incorrect.".
  - With it the change succeeds. The old password is refused and the new one works.
- Second user (created by the admin, not an admin):
  - Sees no notes of the admin. `notes/<admin note id>` answers 404.
  - `users`, `settings` and updating the admin answer 401.
- Reset file:
  - Log `PlainKit: the password of admin@example.org was reset to the one in login/admin-password.txt`.
  - The file password works, the changed one is refused, and the file is removed.
  - The admin's old token answers 401. The second user's session stays valid.
- Admin update check: `GET /api.php/v1` as admin returns `{"updates":[],"message":"Failed to parse updates: ..."}`
  with 200. No error in the Laravel log.
- Reinstall (container removed and created again with the same data): notes, users and passwords kept.
- Memory about 50-60 MB. The data folder is about 300 KB with three notes.

Screenshots (1366x860): `01-notes.png` (note list and an open note), `02-users.png` (user management),
`03-profile.png` (profile with password change and the Encrypt setting).
