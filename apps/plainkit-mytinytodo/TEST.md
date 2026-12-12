# myTinyTodo 1.8.7 for TOS 7: test report

Package: `plainkit-mytinytodo` (x86_64 and aarch64: `maxpozdeev/mytinytodo:1.8.7-apache`, the upstream author's
image, is published for both on Docker Hub). The image is used unmodified (GPL-2.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container with `user: 1000:1000`, a read-only root filesystem, all capabilities dropped and
  `no-new-privileges` (port 8080 as 18135). The image unpacks myTinyTodo into `/var/www/html` on start and runs
  Apache on port 80 as root. The start script does the same unpacking into a tmpfs at `/var/www/html` on every
  start; only the `db` folder (SQLite database and `docker-config.php` with the random salt, created once like the
  image's own entrypoint does) is a volume. Apache runs from a copy of its configuration in `/tmp` with `Listen 8080`
  (same approach as the other PlainKit PHP/Apache packages), and the `db` folder is additionally closed with
  `Require all denied`.
- First start: upstream's web setup (`setup.php`, "create tables") stops with an error in 1.8.7 right after creating
  the tables: the insert of the default list has 4 placeholders for 5 values, so the list "Todo" is not added and the
  settings are not saved. The script runs the same setup step from the command line, then adds the list "Todo" with
  the corrected statement and saves the settings itself.
- Login: myTinyTodo has one optional password and no user names; without it everybody on the network could read and
  change everything. On the first start the script turns password protection on with a random password
  (`passwordHash()`, the same function as the Settings page) and writes it to `login/admin-password.txt` (mode 644,
  readable with File Manager). If password protection was switched off in Settings, the next start turns it on again
  with the password from the file. A file `reset-admin-password` in the login folder sets the password back to the
  one in the file on the next start.
- No outbound connections: the pages load nothing from other hosts.

## Results

- Fresh install: healthy in 10 s, log `PlainKit: created the database, the list Todo and the password`.
- Over plain HTTP from another machine: without signing in the page shows "Public Tasks: No public tasks" and no
  input box. Login with the password from the file works; adding tasks with smart syntax (`+2 ... #home @2026-12-18`)
  sets priority, tags and due date; completing a task, creating a second list "Work" and Settings work.
- Without signing in: `/db/todolist.db`, `/db/docker-config.php`, `/db/` and `/includes/*` answer 403;
  `settings.php` and `setup.php` (also as POST) answer "Access denied! Disable password protection or Log in.";
  `export.php` answers "Access denied."; `feed.php` answers "List is not published."; the API answers 403 "No token
  provided" for reading and for every write (add task, new list, delete list, complete task). `/api.php?_path=/lists/1`
  answers 500 because of an upstream type error in that route; no data is returned.
- Published list (list menu, Share, Publish list): anonymous visitors see its tasks read-only and get its RSS feed and
  CSV export; their write requests are still refused ("No token provided") and nothing was changed in the database.
- Password change in Settings: the old password is refused, the new one works.
- Reset file: log `PlainKit: the password was reset to the one in login/admin-password.txt`; the file password works,
  the changed one is refused, the file is removed.
- Password protection switched off in Settings: everyone has full access until the next start; after restart the log
  says `PlainKit: password protection was off, turned it on again ...`, anonymous visitors see no tasks again and the
  file password works.
- Reinstall (container removed and created again with the same data): 9 tasks, 2 lists and 1 completed task kept, no
  setup message (database already present).
- Memory about 20 MB; the db folder is 84 KB.

Screenshots (1366x860): `01-todo.png` (list with priorities, tags and due dates), `02-work.png` (second list),
`03-settings.png` (Settings with password protection).
