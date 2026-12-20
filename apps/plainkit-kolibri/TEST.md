# Kolibri 0.19.5 for TOS 7: test report

Package: `plainkit-kolibri` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `learningequality/kolibri:0.19.5`: Kolibri v0.19.5 (https://github.com/learningequality/kolibri, MIT), the image
  Learning Equality publishes (Debian trixie, Python 3.12, Kolibri installed from its wheel).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. Kolibri was driven with a
real browser (Chromium through Playwright) at the machine's LAN address, the same as `http://NAS-IP:18209`. The test
script is `tools/kolibri_test.py`.

## Packaging notes

- One container, running as `1000:1000` (the image's own `kolibri` user) with a read-only root file system, all
  capabilities dropped and `no-new-privileges` (`CapEff` 0), `/tmp` on tmpfs (`HOME`).
- Two ports, the same numbers inside the container and on the NAS: 18209 for Kolibri and 18210 for its zip content
  server. Kolibri shows HTML5 apps and exercises in sandboxed iframes from that second origin and the browser builds
  the address from the Kolibri address and `KOLIBRI_ZIP_CONTENT_PORT`, so both must be published under the same
  numbers (checked: the HTML5 resource loads from `NAS-IP:18210`).
- The upstream entrypoint is replaced: it chowns `/kolibri` and drops from root with `setpriv`, which cannot work
  without root. The start command does the rest of what it does (the node ID in `data/.node_id`,
  `MORANGO_SYSTEM_ID` and `MORANGO_NODE_ID` for sync).
- `KOLIBRI_DISABLE_PING=true` turns off the statistics pingback to telemetry.learningequality.org.
- `KOLIBRI_ZEROCONF_ENABLED=false`: the zeroconf (mDNS) announcement and discovery of other Kolibri servers only
  reaches the container network, and on ARM under emulation it stopped the server at start ("OSError: [Errno 92]
  Protocol not available" when it set its multicast socket options, found in the first ARM run). Other Kolibri
  servers are added by address when importing channels or syncing.
- Sign-in. Upstream asks the first visitor to set up the device and create the super admin, so on a new install
  anybody on the network could do it. The start command:
  - writes `login/admin-password.txt` (644) with `admin` and a random password when it is missing;
  - stops with a message when the Username or Password line is missing or wrong;
  - on the first start runs `kolibri manage provisiondevice` (facility "Home", upstream's default preset
    `nonformal`, English as the default language) before the server starts, so the setup wizard never appears;
  - when the file differs from the last applied one (sha256 in `data/.plainkit/applied`, so also on the first
    start) creates the account as super admin with Kolibri's own `create_superuser`, or gives an existing account
    the password from the file and makes it facility admin and super admin again. A password changed in Kolibri
    is kept until the file is edited again.
  - Kolibri writes every management command line to `logs/kolibri.txt`. A first version passed the password to
    `provisiondevice --superuserpassword` and it showed up in that log, so the password now reaches Kolibri only
    through the environment of the one `kolibri manage shell` call (checked: not in the container log or in
    `data/logs`).
- Health check: `data/.plainkit/provisioned` exists and `/api/public/info/` answers (Python `urllib`, the image has
  no curl or wget). `start_period` is 900 s with `start_interval` 3 s: the first start creates the databases, which
  took about 10 minutes on ARM under emulation (15 s on x86).

## x86_64 results

| Check | Result |
|---|---|
| First start | healthy after 15 s (also with the final compose file), facility "Home", `admin` is super admin, no setup wizard |
| Sign in at the LAN address | works with the login file, lands on Device > Channels, wrong password refused ("Incorrect password") |
| Import a channel (CLI, `importchannel` and `importcontent network`, a 18 MB public channel with 5 HTML5 resources) | imported, shown in the library |
| Open an HTML5 resource as admin | shown in the sandboxed iframe from `NAS-IP:18210` (zip content server), text readable |
| Create an account on the sign-in page (upstream default) | works, the account is a learner, Facility pages refused ("You must be signed in as an admin or super admin") |
| Explore without account (upstream default) | library with the imported channel, read only |
| Change password in Profile (learner) | "Your password has been changed.", new password works, old one refused |
| Classes, coach, users (created for the screenshots) | classes with a coach and learners shown under Facility and Coach |
| Restart | healthy after 6 s, users and content kept |
| New Password line in the login file, restart | "password from login/admin-password.txt applied to admin", new password works, old one refused, other users unchanged |
| New Username line (`head_teacher`), restart | new account created as super admin, both admins can sign in |
| Login file with a wrong user name and a 5-character password | the start command prints what the file needs and exits, Kolibri is not started. After restoring the file: healthy |
| Stop and start | stop in 3 s (exit 0), healthy 5 s after start |
| File modes | databases, `options.ini`, `.node_id`, `.plainkit/`, `content/`, `logs/` 600/700, login file 644 |
| Memory | 120 to 230 MB |
| User and capabilities | uid 1000, `CapEff` 0 |
| Outbound connections from the server | none while idle and while learners or guests browse. When an admin opens Learn > Library the server asks studio.learningequality.org (HTTPS) for the Kolibri Library catalog, the same when channels are imported from it (said in the description and the privacy note) |
| Browser | all requests went to the NAS address (ports 18209 and 18210 only) |
| Logs | no error lines, no password in the container log or in `data/logs` |

## aarch64 results

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation
(binfmt). `uname -m` is aarch64 in the container, it runs as uid 1000.

| Check | Result |
|---|---|
| First start | serving after about 10 minutes under emulation (database setup), healthy, no restart, facility and super admin as on x86 |
| Sign in, wrong password, account creation (learner refused on Facility pages), password change in Profile | same results as on x86 |
| Import the same public channel (CLI) | imported in 160 s, 18 MB |
| Open the HTML5 resource | shown in the sandboxed iframe from `NAS-IP:18210`, text readable |
| New Password line in the login file, restart | stop in 6 s (exit 0), healthy after 134 s, applied, new password works, old one refused, learner kept |
| Password in logs | not in the container log or in `data/logs` |
| Memory (under emulation) | about 220 MB after start, 435 MB after the import and browsing |

## Known limits

- No content is included. Channels come from the Kolibri Library (needs internet) or from another Kolibri server on
  the network added by its address. Zeroconf discovery is off, so other Kolibri servers are not found
  automatically.
- Like upstream, learners can create accounts and visitors can explore the content without an account (said in the
  app description with where to change it).
- The login file keeps the last password written to it. After a change in Kolibri it is out of date until edited.
- Importing from a USB drive is not available: the container only sees its own data folder.
