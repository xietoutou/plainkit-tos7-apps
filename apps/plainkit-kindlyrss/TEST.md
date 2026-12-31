# Kindly RSS Reader 0.7.0 for TOS 7: test report

Package: `plainkit-kindlyrss` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub:
`nicoan/kindly-rss-reader:0.7.0` (the project's own image for amd64 and arm64, Kindly RSS Reader: AGPL-3.0) and
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (NGINX's own unprivileged image, BSD-2-Clause, the sign-in gate).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
Kindly RSS Reader was used from a browser (headless Chromium) and curl through the published port over plain HTTP,
with real public feeds.

## Packaging notes

- Upstream has no sign-in at all: anyone who reaches the port can add and delete feeds and make the server download
  any address. So the reader itself publishes no port, and `plainkit-kindlyrss-web` (nginx, uid 1000) in front of it
  asks for the username and password in `config/login.txt` on every page (HTTP basic sign-in, which the Kindle and
  Kobo browsers support). The file is written with a random 16-character password at the first start and read again
  on each start, the password is kept only as a SHA-512 crypt hash in `/tmp`. A broken file (short password, spaces,
  bad username) stops the gate with a clear log line instead of opening the reader.
- Both containers run as `user: 1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root
  file system (`/tmp` on tmpfs). Writes go to `data/` (`/home/kindlyrss/data`) and `config/`.
- `umask 077` before the reader starts: the database, the saved articles, pictures and site icons and `config.json`
  are 600, folders 700 (upstream's are 644). `config.json` (reading settings) is written with upstream's defaults
  when it is missing: the image keeps its copy inside the data folder that the volume covers, and without it
  upstream logs an error at each start.
- The program does not handle SIGTERM (as process 1 a stop took 10.6 s and ended with exit 137). The shell stays
  process 1 and passes the signal on: a stop now takes under 1 s and ends with exit 0.
- Health checks: the reader answers `GET /` on 127.0.0.1:3000 inside its container, the gate proxies
  `/plainkit-health` to it, which only 127.0.0.1 inside the gate container may use (403 from the network).
- Upstream fetches new articles only when a feed is opened and its last check is more than 120 minutes old, there is
  no background polling and no update check.
- Upstream limits that are stated in the description: an article is taken from its web page, and pages without
  a `main` or `article` element (xkcd) give the upstream error page. Pictures over 2 MiB are saved cut off (the
  program writes a downloaded picture with one `write` call, tokio writes at most 2 MiB per call). Articles and
  pictures are kept until their feed is deleted, feeds that carry whole articles with many pictures can be large
  (Smashing Magazine: 40 articles and 364 pictures, 150 MB).

## Results (x86_64)

| Check | Result |
| --- | --- |
| Install as the App Center does it (data owned by 1000, pull, create, start) | healthy after 10 s, `id` uid=1000 gid=1000 |
| First start log | `default reading settings written to data/config.json`, `new sign-in written to config/login.txt`, `sign-in set from config/login.txt`, no error |
| No sign-in / wrong password / password from the file (`/`) | 401 / 401 / 200 |
| No sign-in on `/static/...`, `/articles/...` | 401, 401 |
| `/plainkit-health` from the network | 403 |
| Reader port 3000 from the host | not published (connection refused) |
| Add feeds: Rust Blog (Atom), NASA Image of the Day, BBC News, The Verge, Ars Technica, Hacker News, Smashing Magazine, GitHub Blog, NPR, ScienceDaily, LWN.net | listed with titles, site icons and article counts, first 3 articles of each open (200) |
| Feeds whose articles cannot be shown (upstream) | xkcd (no `main`/`article` in the page), The Guardian (same) |
| Add a page that is not a feed / text that is not an address | upstream error page (500), nothing added |
| Article pictures | saved under `data/articles/<feed>/static`, served from the NAS (NASA picture 932 KB shown whole) |
| Reading settings: dark theme, zoom (form posts of the settings page) | 200, stored in `data/config.json`, kept after down/up |
| Delete feed (trash button) | 303, feed gone, its `data/articles/<feed>` folder removed (data 176 MB to 30 MB) |
| Browser: feed list, article list, article with picture, article text, add feed, settings, dark theme, e-reader size (758x1024), phone (390 px) | PASS |
| `docker compose down` / `up` | healthy after 8 s, 12 feeds, settings and sign-in kept |
| Change username and password in `login.txt`, restart | old 401, new 200 (`reader.kindle` / password with `!` and `_`) |
| Password shorter than 8 characters in `login.txt` | gate does not start: `the password in config/login.txt must have 8 to 64 characters and no spaces` |
| `login.txt` deleted, restart | new file with a new random password, 200 with it |
| `docker kill` reader then start | healthy after 8 s, 200 |
| `docker stop` | gate 0.72 s, reader 0.43 s, both exit 0 |
| `CapEff`, write to `/` (both containers) | `0000000000000000`, `Read-only file system` |
| Files | `data/` 600 (folders 700), `config/login.txt` 600 |
| Browser requests to other hosts (all pages above) | none |
| Connections of both containers during 3 idle minutes after a restart, from `/proc/<pid>/net` every second | reader: none, gate: only the reader (172.22.0.2:3000) and Docker DNS (127.0.0.11) |
| Memory | reader about 18 MB while fetching, 2.6 MB idle, gate 2.5 MB. Images: 25.5 MB (reader), 60.8 MB (nginx) |

## Results (aarch64)

The arm64 images of the same tags, run under QEMU (`uname -m` aarch64, `docker image inspect` arm64 for both images):
both healthy, uid 1000, first start log as above, no sign-in 401, wrong password 401, the file's password 200, NASA
Image of the Day and Rust Blog added (60 and 10 articles), articles open (200), pictures saved and served, dark theme
stored in `config.json`, restart keeps the feeds, `docker stop` gate 0.99 s and reader 0.79 s (exit 0).
