# Easy!Appointments 1.5.2 for TOS 7: test report

Package: `plainkit-easyappointments` (x86_64 and aarch64: `alextselegidis/easyappointments:1.5.2`, the author's own
image, `mariadb:11.8.10-noble` and `busybox:1.37.0-musl` are published for both on Docker Hub). The images are used
unmodified (GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The app was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (busybox, read-only, no capabilities): creates the database passwords (owner-only) and
    `login/admin-password.txt` with a random 20-character password (mode 644, readable with File Manager), then
    waits.
  - `-db` (MariaDB 11.8): database `easyappointments`, utf8mb4.
  - the app (PHP 8.5 with Apache): read-only root filesystem, all capabilities dropped, `no-new-privileges`.
- The image's entrypoint writes `config.php` and the mail settings into the program folder and appends a fixed
  `base_url` (`http://localhost` by default) to the CodeIgniter config. That line would break every link and asset
  when the app is opened by the NAS address, and the program folder is read-only here. The entrypoint is not used:
  - Every start builds the web root in `/tmp/ea` (tmpfs): `index.php` and the `application` folder (6 MB) are
    copied from the image, `system`, `vendor`, `assets` and `storage` are symlinks.
  - `config.php` (mode 600) is written there with the database settings. Without the appended line, upstream takes
    the base URL from each request, so links and assets use the address the browser used.
  - Apache runs from a copy of its configuration in `/tmp/apache2` on port 8080 (published as 18139), with the
    document root `/tmp/ea`. `application`, `system`, `vendor`, `storage`, `config.php`, `composer.*` and `*.md`
    are denied.
- Writable places: `storage` (volume: sessions, uploads, logs, backups), `config` (volume: `email.php`),
  `/tmp` and Apache's run and lock folders (tmpfs).
- First start, instead of the web installer that any first visitor could complete: a small console controller is
  put into the copied application folder and run with `php index.php plainkit setup`, then removed. It does what the
  web installer does: the migrations, the administrator (user `admin`, e-mail `admin@example.com`, the password
  from the file), the company settings, and the sample service, provider (Jane Doe) and customer (James Doe).
  Later starts run the migrations only.
- Mail: `config/email.php` is created on the first start (PHP `mail` by default, with empty SMTP fields) and
  copied into the application on every start. The container has no `sendmail`, so e-mail needs an SMTP server
  there.
- Password reset: a file `reset-admin-password` in the login folder makes the next start do the following.
  - The password is set, with a new salt and the app's own `hash_password`, for the administrator with the user name
    in the file, or for the oldest administrator if that name is gone.
  - All session files are removed, which signs everyone out.
  - The file is removed.
- Outbound connections: none seen. The booking page and the backend load everything from the app (no requests to
  other hosts in the browser). Google Calendar sync is off.

## Results

- Fresh install: the database initialises, then the app logs `PlainKit: installed Easy!Appointments with the
  administrator admin and the password from login/admin-password.txt` and Apache starts about 8 s after the database
  is ready. The app container runs as uid 1000.
- Over plain HTTP from another machine (`isSecureContext` false):
  - The booking page at `/` shows the company, the service and provider, a calendar and free time slots. All asset
    URLs use the LAN address.
  - A customer booking for Wednesday 16 December, 10:00 (Maria Lopez, with e-mail, phone and a note) went through
    the three steps and ended with "Your appointment has been successfully registered!".
  - The e-mails to customer and provider fail with "Could not instantiate mail function" (no SMTP server set). The
    error is logged and the booking is saved, as upstream intends.
  - Admin login with the file password works. The calendar shows "10:00 am - 10:30 am Service - Maria Lopez" on
    16 December, and Customers lists Maria Lopez and James Doe.
  - No console errors.
- Without signing in:
  - `/index.php/calendar` and `/index.php/customers` redirect to the login page, `/index.php/backend` to the calendar
    (then the login).
  - `/index.php/api/v1/appointments` answers 401.
  - `/index.php/installation` redirects to the booking page. `POST /index.php/installation/perform` is refused with
    403 (CSRF) and does nothing on an installed app.
  - `/index.php/console/install` answers "No direct script access allowed". `/index.php/plainkit/setup` answers 404.
  - `/config.php`, `/application/...`, `/system/...`, `/vendor/...`, `/storage/logs/`, `/storage/sessions/`,
    `/composer.json` and `/README.md` answer 403.
- Password change (menu Admin User, Account): the new password works, the old one is refused.
- Reset file: log `PlainKit: the password of admin was reset to the one in login/admin-password.txt`, the file and
  the old session files are removed, the file password works and the changed one is refused.
- Reinstall (containers removed and created again with the same data): no new install. Data kept: the appointment
  and both customers.
- Memory: about 65 MB for the app and 130 MB for MariaDB. `db` is about 164 MB after install (InnoDB files),
  `storage` under 1 MB.

Screenshots (1366x860): `01-booking.png` (booking page, date and time), `02-confirm.png` (booking confirmation
step), `03-calendar.png` (backend calendar, month view).
