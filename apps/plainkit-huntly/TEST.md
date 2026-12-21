# Huntly 0.6.6 for TOS 7: test report

Package: `plainkit-huntly` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`lcomplete/huntly:0.6.6` (the project's own multi-arch image, Huntly: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. Huntly was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The feeds, pages
and highlights in the tests and screenshots are made up: two RSS feeds and their pages were served from a small test
web server on the test network, three pages were saved through the API the browser extension uses.

## Packaging notes

- One container, `1000:1000` (upstream's image runs as root), all capabilities dropped, `no-new-privileges`,
  read-only root file system. Everything is kept in `data/` (Huntly runs there, so its Markdown export cache, which
  upstream writes to the working directory, is in `data/markdown_cache`). `/tmp` is a tmpfs that allows running
  code: the SQLite driver unpacks its native library there and cannot load it from a `noexec` mount.
- Sign-in key: upstream signs its sign-in tokens (JWT, valid 365 days) with a fixed key from its public
  `application.yml`, so anybody can make a valid token for any Huntly that keeps the default. Tested: on upstream's
  defaults a token made with that key is accepted (200, signed in as `admin`). Here each install gets a random
  64-byte key in `data/.plainkit/jwt-secret` (600), passed with upstream's `HUNTLY_JWTSECRET` setting (not on the
  command line).
- Account: Huntly has one user, created by the first visitor of the page (sign-up is open until then). Here the
  account is created on the first start from `login/login.txt` (644, random password when missing): the entrypoint
  starts Huntly bound to 127.0.0.1 inside the container, signs up through the API, stops it and starts it normally.
  So the page never answers on the network before the account exists. The healthcheck counts only after that.
  After that the file is not read, the user name and password are changed in Huntly (Settings > Account).
- Forgotten password: upstream has no way. Here the login file is used: user name, new password, a line
  `Reset: yes`, then a restart. The entrypoint sets them with a small Java program run with the JDK in the image
  and the SQLite and Spring Security (bcrypt) libraries from Huntly's own jar, replaces the sign-in key (everybody
  is signed out, also the browser extension) and changes the line to `Reset: done`.
- Java heap: `-Xmx384m` with the serial collector (upstream: 1 GB), JVM time zone UTC (upstream: GMT+8).
- Nothing else changed. Huntly has no update check or telemetry, its pages load nothing from other hosts.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: key and `login/login.txt` written, account created, healthy after about 15 s. Process uid 1000, CapEff 0, NoNewPrivs 1. Writing outside `data/` fails (read-only root) | PASS |
| Sign-in with the file's password works, a wrong password is refused. Sign-up refused (one user). The API without a token is 401, the MCP endpoints without a token are 401. A token made with upstream's default key is refused (401) | PASS |
| Cross-site: a preflight from another origin is refused (403), no CORS headers are sent | PASS |
| Feeds: two feeds followed (preview, follow, fetched: 9 entries), unread counts, entry view (marks it read), read later, star, library, highlights, search (Lucene), OPML export. Pages saved through the extension API appear in the library | PASS |
| Markdown export of the library: ready, download works (Markdown files of the pages and highlights). The download without a token is 401, a file name with `../` is refused | PASS |
| Password changed in Settings > Account: the new one works, the old one is refused. Login file edited later without `Reset`: ignored. Reset with the file (other user name and password, `Reset: yes`, restart): the new ones work, the changed password is refused, a token from before is refused, the file says `Reset: done`, later restarts change nothing | PASS |
| Login file with a bad password (`short`, or with a space on a fresh install): the message, the app does not start until the file is fixed, no account created. Custom user name `reader.one` on a fresh install: that account is created (no `admin`) | PASS |
| Browser: signed in (home, feeds, entry, library, read later, starred, highlights, search, X, all settings pages) and signed out, it contacts only the app's host | PASS |
| Connections: no outgoing connections during a 120 s watch while idle (feeds are fetched from their own sites every 10 minutes) | PASS |
| No passwords, tokens or the key in the logs | PASS |
| `docker restart`: answering after 7.1 s, tokens stay valid. `docker kill` then start: 7.3 s. `docker stop` 1.0 s (exit 143: the JVM's normal exit on SIGTERM after its shutdown hooks). Compose down and up: healthy after 10.8 s, data kept | PASS |
| Memory: about 400 MB (Java heap up to 384 MB). Image: about 347 MB download, 563 MB unpacked | PASS |

## aarch64

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation from
a fresh, empty data directory. The first start (two JVM starts) took 243 s under emulation. The LAN address was
asked twice a second during it: no answer until the account existed, the first answer said that the account is set.
`uname -m` aarch64, uid 1000, CapEff 0. Sign-in with the file's password, sign-up refused, a feed followed and
fetched, then a reset with the file worked (new password signs in, the old token is refused).

## Notes for users

- The browser extension (Chrome Web Store, "Huntly") is the main way to save pages: enter `http://NAS-IP:18231` as
  the server address in it.
- AI features need your own API key (Settings > Huntly AI) and send article text to that provider.
- `data/.plainkit/jwt-secret` is the sign-in key: keep it with backups, do not share it.
