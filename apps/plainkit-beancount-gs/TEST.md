# beancount-gs 1.2.3 for TOS 7: test report

Package: `plainkit-beancount-gs` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `xdbin/beancount-gs:1.2.3`: beancount-gs 1.2.3 (https://github.com/BaoXuebin/beancount-gs, MIT), the image
  published by the author on Docker Hub: one Go program on Alpine that serves the web interface and its API, with
  Beancount 2.3.6 (GPL-2.0, Python 3.11 in `/app/venv`) for `bean-query`, `bean-report` and `bean-check`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The app was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All entries are made-up
test data (`tools/beancountgs_test.py seed`).

## Packaging notes

- One container, `plainkit-beancount-gs`, port 18196 to 8080 (`-p 8080`, upstream uses 80). Runs as `1000:1000`
  with a read-only root file system, all capabilities dropped and `no-new-privileges`, `/tmp` on tmpfs.
- Working directory `/app` (upstream): config, logs and account icons are folders of the package there, the ledgers
  are in `/data/beancount` (`ledgers`). The upstream default icons are copied into `icons` at every start without
  overwriting, as the upstream start command does. The start command sets `umask 077`: ledger files, settings and
  logs are owner-only (600, folders 700).
- Sign-in. Upstream opens a ledger with its name and a secret: the ledger id is the SHA-1 of both, it is the folder
  name of the ledger, its key in `ledger_config.json` and the token the browser sends (`ledgerId` header). A name
  that does not exist yet is created by that same request, for anyone, unless `config/white_list.json` lists the
  allowed names. A new install shows a setup page that asks for a server secret printed in the log. The start
  command (`/bin/sh` of the image, Python of the image for the JSON files):
  - writes `login/admin-password.txt` (mode 644: `Ledger: home`, a `Secret:` line with 24 random hex characters and
    a note on how to change it) when the file is missing;
  - stops with "PlainKit: login/admin-password.txt needs a Ledger line (1 to 64 letters, digits or . _ @ -) and a
    Secret line (12 to 64 of them)" when a line is missing or wrong (the container then restarts until the file is
    fixed). The character set keeps both values safe in JSON and in the shell;
  - writes `config/config.json` when missing (ledgers in `/data/beancount`, CNY, start date 1970-01-01,
    `Equity:OpeningBalances`, backups on: the upstream defaults), so the setup page is never shown;
  - writes `config/white_list.json` with the ledger name when missing and adds the name when it is not in the list;
  - when a ledger with that name exists under another id (the Secret line was changed), renames its folder to the
    new id and rewrites its entry in `ledger_config.json` (written to a temporary file, then renamed). The ledger id
    appears nowhere else in the ledger files (checked with grep), so nothing else changes;
  - starts the server and, when the ledger does not exist yet, creates it with the request the sign-in page sends,
    as soon as the server answers, so nobody on the network can claim the name first;
  - forwards SIGTERM to the server and waits for it.
- Kept from upstream and said in the description: the list of ledger names and their creation dates
  (`GET /api/ledger`) and the server settings (`GET /api/config`: data path, currency, start date) are public. A
  token does not expire, it changes only with the secret. The setup endpoint (`POST /api/config`) stays, guarded by
  the random server secret that upstream creates and prints at every start (container log only).
- Upstream behaviour found in the test and said in the description: the source file editor (`/api/auth/file`,
  `/api/auth/file/content`) does not check the path, so a signed-in user can read files outside the ledger folder
  that uid 1000 can read in the container (for example `config/config.json`, `login/admin-password.txt`,
  `ledgers/ledger_config.json` with the ids of other ledgers) and write in the package folders. Writing elsewhere
  fails (read-only root file system). Anonymous requests to these routes get 401. With the one ledger of the
  package this is the owner's own data, with several ledgers they are not isolated from each other.
- Upstream quirks: the version shown in the page footer and returned by `/api/version` is v1.2.2, the tag v1.2.3
  did not change that string (two fixes since 1.2.2: editing entries with a currency conversion, keeping entry
  metadata on edits). The interface is in Chinese only. The container uses UTC, so the creation date of a ledger can
  be a day off, the date of an entry is the one picked in the form.
- Health check: `wget` of `/api/version` in the container (busybox of the image).

## Results (x86_64)

- Fresh install: healthy after 10 s (pull excluded). The log shows "PlainKit: new secret in
  login/admin-password.txt", "PlainKit: ledger name home added to config/white_list.json" and "PlainKit: ledger home
  created". The package's compose file and the tested one are identical (paths aside).
- Anonymous API calls: accounts, entries, file list and stats answer code 401. Wrong secret: code 1006, no token.
  Another ledger name with any secret: code 1006, nothing created (the list still shows only home). Setup with a
  guessed server secret: code 1008. The file secret gives the token, the 53 accounts of the template are then
  listed. A changed token: 401.
- Browser (LAN address): the home page lists the ledger home, clicking it opens the sign-in form. A wrong secret
  stays on the form ("密码错误", no token stored), the file secret opens the month view.
- Bookkeeping: 24 made-up entries over November and December added through the API (opening balances, rent, salary,
  food, transport, a credit card purchase), one more added with the form (payee, description, coffee expense and
  Alipay account with the amount): "添加成功" and the entry in the list. Accounts, statistics (monthly chart for
  November and December), events and calendar show the data. `bean-check` reports no error.
- Source files: the file list shows the ledger files, saving `history.bean` keeps the previous version in `bak/`.
- Restart: stop in about 0.5 s (exit 143 after SIGTERM), healthy again after 6 s, the same secret opens the ledger
  with the same entry count as before, no PlainKit line (nothing to do).
- Secret changed in the file, restart: "PlainKit: secret of ledger home changed, the old secret no longer opens it",
  the old secret gets 1006, the new one opens the ledger with all entries. Another restart changes nothing.
- Secret of 5 characters: the container stops with the PlainKit line above and restarts until the file is fixed.
- File deleted, restart: a new 24-character secret is written (mode 644), the ledger is moved to it with all
  entries, the previous secret gets 1006.
- Ledger line changed to family: the name is added to the allow list and an empty ledger family is created, home
  still opens with its secret, any other name gets 1006.
- Ledger deleted in the settings page (删除账本): its folder is removed, after the next restart an empty ledger home
  is created again.
- Uninstall (data kept) and install again: healthy after 10 s, secret and entries kept, no PlainKit line.
- Logs: no secret in the container log or in `logs/gin.log`. The container log shows the ledger folder paths
  (upstream), `gin.log` does not.
- Processes: the start shell as PID 1 and `/app/beancount-gs` as uid 1000, `CapEff` 0. `bean-query` runs for a
  moment for each page.
- Memory: about 8 MB idle, about 19 MB after the browser test.
- Network: connections of the container sampled every 5 s for 70 s during the browser test: only the browser to
  port 8080 and loopback (health check and the creation request). Requests of the browser to other sites: only the
  GitHub star badge from img.shields.io.

## Results (aarch64, QEMU)

Same compose file with the arm64 image (`docker image inspect` gives arm64, `uname -m` aarch64).

- Fresh install: healthy after 9 s, the same three PlainKit lines as on x86. uid 1000, `CapEff` 0, Beancount 2.3.6.
- The same API checks as on x86 with the same results (401, 1006, 1008, token, changed token 401).
- The same made-up entries and browser test: the form entry is saved and listed (the list reloads more slowly under
  emulation), accounts, statistics, events and calendar show the data, `bean-check` reports no error.
- Restart: stop in about 0.5 s, healthy again after 11 s, the secret still opens the ledger, the ledger is not
  created a second time.

## Screenshots

1. `01-sign-in.png`: the sign-in form of the ledger home.
2. `02-month.png`: the month view with the made-up December entries.
3. `03-new-entry.png`: a new entry in the form (coffee paid with Alipay).
4. `04-accounts.png`: asset accounts with balances.
5. `05-stats.png`: statistics with the monthly income and expense chart.
6. `06-calendar.png`: the calendar of December.
