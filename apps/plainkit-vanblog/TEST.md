# VanBlog 2.8.2 for TOS 7: test report

Package: `plainkit-vanblog` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `mereith/van-blog:v2.8.2`: the official VanBlog image (GPL-3.0), built by the project from
  https://github.com/Mereithhh/vanblog. It contains the Node.js server (API and admin), the Next.js website and
  Caddy as web server in front of both. The package uses the SQLite mode of VanBlog, so no database container is
  needed.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The admin and the blog were
used from another machine through the host's LAN IP over plain HTTP, the way users open them on a NAS. The sample
content in the screenshots (site name, one category, two short posts) was written for this test.

## Packaging notes

- One container, `plainkit-vanblog`. Port 18191 to 8080, where Caddy serves the blog, the admin at `/admin` and the
  API. The image's Caddy config listens on 80 and 443 and gets certificates, the start command writes a copy of it
  to `/tmp` with only the plain HTTP server, on 8080, and the Caddy admin API on 127.0.0.1. The VanBlog server keeps
  its upstream ports inside the container (3000 API, 3001 website), they are not published.
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs). The image runs as root by default, nothing in the app needs it. `TZ=UTC`.
- Database: `VAN_BLOG_DATABASE_DRIVER=sqlite` with the database at `data/vanblog.db`. Uploads go to `static/`, logs
  and the upstream `restore.key` to `log/`.
- The Next.js website writes into its `.next` folder at start and while it renders pages. That folder is in the
  image and not writable for uid 1000. The start command builds the app folder in `/tmp/app` from links to the
  image and a copy of `.next` (about 9 MB) and sets `VAN_BLOG_BASE_APP_DIR=/tmp/app`, which upstream provides for a
  different app folder.
- Updates over the air are off (`VAN_BLOG_DISABLE_OTA=true`): VanBlog would download newer versions into
  `data/ota` and run them, the package pins the version of the image.
- Sign-in: upstream lets the first visitor of the admin create the administrator (init page). On a NAS anyone on
  the network could do that first. The start command:
  - writes `login/admin-password.txt` (User `admin` and a random password) when the file is missing;
  - checks the file (User: lower-case letters, digits, dot, dash, underscore, Password: at least 10 characters,
    otherwise the container stops with a message);
  - when the file is new or changed (a SHA-256 of user and password is kept in `data/.plainkit/applied`), it starts
    VanBlog without Caddy, so nothing is reachable from outside, creates the administrator through the upstream
    init API, or sets user and password with the upstream restore key when the blog exists already, checks that the
    credentials sign in, stops all processes of this first run, waits until ports 3000 and 3001 are free and then
    starts Caddy and VanBlog normally. The password is sent the
    way the upstream admin page sends it (hashed with the user name), the start command checks this against the
    server's own password function before it is used.
  A password changed in the admin stays until the file is changed, a changed or deleted file resets it.
- Health check: `/api/public/meta` and the home page through Caddy on 8080.
- Upstream behaviour kept as is: VanBlog writes its restore key into `log/restore.key` and prints it in the
  container log at each start, the key can reset the administrator. The server asks api.mereith.com for the latest
  version. Without a site address in the settings VanBlog logs a sitemap error ("Invalid hostname"), the important
  note asks users to enter the address of their blog.

## Results (x86_64)

- Fresh install: healthy after 15 s (pull excluded). The log shows the PlainKit lines about the new password file
  and the applied password. The package's compose file and the tested one are identical (paths aside).
- `/`, `/admin/` and `/api/public/meta` answer 200, `/api/admin/meta` without sign-in answers 401. The init API
  answers "already initialised", the restore API with a wrong key 401, admin API calls without sign-in 401.
- Listening: 8080 (Caddy), 127.0.0.1:2019 (Caddy admin API), 3000 and 3001 inside the container, Docker's DNS.
- In the browser at the LAN address: the admin sign-in page works with the password from the file (so the hash of
  the start command matches the one of the admin page), a wrong password is refused. Overview, article list,
  editor with preview, a new category and two posts, the public home page and a post page work.
- Restart: stop about 0.6 s (exit 0), healthy again after about 8 s, no PlainKit line, the password and the data
  are kept.
- Own password and another user name (`writer`) written into the file: applied at the next start, the new
  credentials work, the old ones are refused.
- Own password changed again in the file while the app ran: applied in about 5 s at the next start.
- Password changed in the admin (upstream user settings API): the new password works, after a restart with the
  file unchanged it still works (no PlainKit line). A new password written into the file afterwards replaces it at
  the next start, the admin password is then refused.
- Invalid file (a 5-character password, an upper-case user name): the container stops with "PlainKit:
  login/admin-password.txt needs a Password line (at least 10 characters)" or "... needs a User line (lower-case
  letters, digits, dot, dash, underscore)" and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new random password for `admin` is written and works,
  the previous credentials are refused.
- Container recreated (down and up): password, posts and settings kept, no PlainKit line.
- Logs: no password in the container log or in `log/`. The upstream restore key is in both, as described above.
- Processes run as uid 1000 (node, caddy, next-server).
- Outbound connections of the server seen after a restart: api.mereith.com (version check). The admin and the blog
  pages loaded nothing from other sites in the browser.
- Memory: about 250 to 290 MB.

## Results (aarch64, QEMU)

- Image `mereith/van-blog:v2.8.2` (linux/arm64), run under QEMU user emulation on x86_64.
- Fresh install: healthy after 60 s under emulation, with the same three PlainKit lines as on x86_64 (new password
  file, applying, applied).
- `/`, `/admin/` and `/api/public/meta` answer 200, `/api/admin/meta` without sign-in 401. The file password signs
  in, a wrong one is refused, the init API answers "already initialised".
- The first test run under QEMU showed that the processes of the first run were not all stopped (under QEMU their
  command line starts with the emulator, not with `node`), so the website could not bind 3001. The start command
  now stops every process of that run and waits for the ports, and the rerun shows no "address in use" error, the
  website runs under the VanBlog server as upstream intends.
- Restart: healthy again after 34 s under emulation, no PlainKit line, the password still works.
- `uname -m` in the container: aarch64.
- Memory: about 760 MB under emulation.

## Screenshots

1. `01-sign-in.png`: admin sign-in page.
2. `02-overview.png`: admin overview with two posts.
3. `03-editor.png`: Markdown editor with the live preview.
4. `04-blog.png`: the public home page of the blog.
