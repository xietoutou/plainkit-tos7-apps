# Request Inbox 1.2.0 for TOS 7: test report (package 1.2.0.1)

Package: `plainkit-requestinbox` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`jesusnoseq/request-inbox:1.2.0` (the project's own image, Request Inbox: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers are created and started. Request
Inbox was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The
inboxes and requests in the tests and screenshots were made by a script for the test (a made-up shop and CI server).

## Changes since package 1.2.0 (review of 2027-01-01, x86_64)

The review said "could not be opened after installation", the aarch64 package of the same files was listed on
2026-12-30.

| Review item | Change |
|---|---|
| Web page not reachable | The web container waited for the API's health check before it started, so nothing answered for that time (11 s on the test PC). Now both start together and nginx looks up the API at request time: `/` answers 200 after 1.3 s, also while the API is down |
| C2 intellectual property | The store text names the author (jesusnoseq), the license (Apache-2.0) and says the package is unofficial. The icon was drawn for this package. License and source are in the README |
| C9 description | Each function in the description was checked again in the browser: one click makes an inbox, requests appear live with method, path, headers, body and time, JSON viewer, Copy cURL, own status code, headers and body, callbacks, API page |
| T1 CVE | 1.2.0 is upstream's newest image (2026-10-23), there is no later one to move to. The findings are in Alpine packages and the Go library of that image. Both containers run as uid 1000 without capabilities on a read-only file system, and curl is not used. The package moves to the next upstream image when it is out |

## Packaging notes

- Upstream's image starts nginx (the web page) and the API together as root with supervisord. Here the same image
  runs as two containers, both `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file
  system, `/tmp` a tmpfs. The API container runs `/app/api` (Badger database in `data/`), the web container runs
  nginx with a config written to `/tmp` at start: the page, and `/api/` passed to the API container. Both
  start together, nginx finds the API through Docker's DNS at request time.
- Session key: upstream's code has fixed defaults for `JWT_SECRET` and the token salt. Random ones are written to
  `secrets/` (600) on the first start and exported to the API only, so they are not in `docker inspect`.
- Stop signal: the image's stop signal is SIGQUIT (for nginx). On SIGQUIT the Go API printed its goroutines and
  ended with exit code 2 without closing the database. The API container uses SIGTERM: it ends with "Goodbye!",
  the database closed, exit 0.
- Web page fixes, made at each start on a copy of the page in `/tmp` (about 2 MB), each start stops with a message
  if a later image no longer matches:
  - The page in the image was built without its API address (the build sets `REACT_APP_...`, the code reads
    `VITE_...`), so it called `undefined/api/...` and showed "Could not fetch inbox." on every inbox. The address is
    set to the page's own address (`window.location.origin`), so the page calls `/api/` there and shows full inbox
    addresses (`http://NAS-IP:18239/api/v1/inboxes/ID/in`).
  - `index.html` loads web fonts from `fonts.googleapis.com` / `fonts.gstatic.com` and upstream's site analytics
    from `analytics.ahrefs.com`. These lines are taken out.
  - The API page (Swagger, `openapi.yaml`) listed upstream's online server first, so "Try it out" would have sent
    calls there. It lists only this server (`/api/v1`).
  - Login, Sign up and the "Create Your Free Account" note are hidden by a small script added to the page:
    they lead to GitHub or Google sign-in, which needs an OAuth app of the user's own and answered 500 here.
- Origin header: the API's CORS list is made for upstream's domain and refused the page on the NAS address. nginx
  does not pass the Origin header to the API (the page and the API are on the same address).
- Server settings: usage statistics (PostHog) off (`ENABLED_MONITORING=false`, upstream's default), log level INFO.
  Listing of inboxes on (as in upstream's compose, needed for the Inbox list without sign-in). Callbacks: upstream's
  URL check on, internet and private (LAN) addresses allowed, loopback and link-local (169.254.x.x) refused,
  redirects not followed.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy after 11 s. Both processes uid 1000, CapEff 0, NoNewPrivs 1. Writing to `/app`, `/etc` and `/usr/share/nginx/html` fails (read-only). `secrets/jwt_secret` and `jti_salt` made, 600, 64 characters | PASS |
| `/` 200, the served `index.html` has no Google font or ahrefs address, the patched page calls `/api/` on the page's own address | PASS |
| Create New Inbox in the browser: a new inbox page opens with its full address. Inbox list shows the inboxes with name and response code | PASS |
| Requests sent with curl and a script (POST with JSON, GET with a query, any path after `/in`): shown live on the inbox page with method, path, headers and body, JSON viewer, Copy cURL | PASS |
| Response: name, status code 201, headers and body changed through the API, the inbox answers with them. Clear requests: 204, list empty | PASS |
| Callback from inbox A to inbox B (service name of the API, a private address): B receives the request with the set header and body, A shows the callback answer 200. Callback to `127.0.0.1`, `localhost` or `169.254.169.254`: refused when saving (400 with the reason). Callback to an unreachable LAN address: saved, the error is shown on the request | PASS |
| Browser on home, inbox list, an inbox, docs, API page and about: only the app's host. The frontend's PostHog has no key in this image and sent nothing. Both containers: no connections to other hosts during a 130 s watch while browsing and sending requests | PASS |
| Secrets not in the logs or in `docker inspect` | PASS |
| `docker restart`: healthy after 5.1 s, inboxes and requests kept. `docker stop` 5.4 s (the API waits its 5 s shutdown time), exit 0 for both. `docker kill` then start: 5.0 s. Compose down and up: 5.1 s, inboxes, requests and the session key kept, a new request is captured | PASS |
| Memory: about 13 MB (API) and 5 MB (nginx). Image: about 144 MB | PASS |

## Results (aarch64)

The arm64 image of the same tag, run under QEMU (`uname -m` aarch64 in both containers, the API program's ELF
machine type 0xb7, aarch64): both healthy, uid 1000, `/` 200, an inbox made and a request captured and read back,
the page fixes applied (API address, `plainkit.js`, `openapi.yaml` server), `docker stop` 5.4 s (exit 0 for both).

## Notes for users

- There is no sign-in. Everyone who can open the page can create, change and delete inboxes and read the requests
  in them: keep the app on your LAN and do not send real passwords, tokens or keys to an inbox.
- Requests stay until you clear them (Clear Requests) or delete the inbox (bin icon in the Inbox list).
- Callbacks can reach the internet and the LAN (including the NAS's LAN address and other apps' ports).
