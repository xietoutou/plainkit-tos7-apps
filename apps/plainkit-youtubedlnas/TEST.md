# youtube-dl-nas 26.1105 for TOS 7: test report

Package: `plainkit-youtubedlnas` (x86_64 and aarch64: `modenaf360/youtube-dl-nas:26.1105`, the upstream author's own
Docker Hub image, is published for both). The image is used unmodified (MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container with `user: 1000:1000`, a read-only root filesystem, all capabilities dropped and
  `no-new-privileges` (port 8080 as 18134). The image runs as root by default (`PUID`/`PGID` 0) and its start
  program `runtime.py` writes the rendered settings file `Auth.json` and the nginx runtime folder `.runtime` into the
  program folder `/usr/src/app`. The start script therefore copies the program folder (without `docs`, `tests` and
  `metadata`) to `/tmp/app` on tmpfs at every start and runs `runtime.py` from there (`APP_DIR=/tmp/app`,
  `AUTH_FILE=/tmp/app/Auth.json`). As a non-root process `runtime.py` skips its chown step and starts nginx, the web
  server and the MCP server without gosu. State stays in the volume `/usr/src/app/metadata` (`STATE_DIR`), downloads
  in `/downfolder`.
- Sign-in: the app has one account whose ID and password come from the environment. On the first start the script
  writes `login/admin-password.txt` (mode 644, readable with File Manager) with `ID: admin` and a random password,
  and at every start it exports `MY_ID` and `MY_PW` from that file. Users change them by editing the file and
  restarting. If the ID or Password line is missing or empty the container stops with a clear message instead of
  starting without a password.
- yt-dlp updates: upstream installs the newest yt-dlp with pip at start and every hour, and nlptutti (used by
  Subtitle QA) at start. As uid 1000 with a read-only root, pip falls back to a user install into
  `/tmp/app/.runtime/home/.local`. The script puts its `bin` first in `PATH` and creates the user site-packages
  folder before the start, so that the web server process also loads nlptutti from there (Python adds the user
  folder to `sys.path` only if it exists when the process starts).
- Terms of Use: upstream shows a disclaimer page (`/terms`) before the login page on the first visit; accepting it
  only stores `TERMS_ACCEPTED` and gives no access. Kept as upstream.
- Outbound connections, written in the description: pypi.org (yt-dlp and nlptutti updates), the sites users
  download from, fonts.googleapis.com / fonts.gstatic.com (Roboto font on every page) and thumbnails from the video
  sites (i.ytimg.com for YouTube) in the browser.

## Results

- Fresh install: healthy in 10 s, log `PlainKit: created login/admin-password.txt`; yt-dlp updated
  2026.10.26 -> 2026.12.06 and nlptutti 0.0.0.27 installed; `/health` reports `subtitle_qa.available: true`.
- Over plain HTTP from another machine: terms page, then sign-in with `admin` and the password from the file works
  (`isSecureContext` false; no page needs it). The Copy buttons on AI Connect still work ("Copied to clipboard.").
- Downloads: a YouTube video at 360p (534 KB mp4), the same as MP3 audio (117 KB, ffmpeg conversion) and English
  subtitles were downloaded through the queue, files owned by 1000:1000 in `downloads`. The video site offered no
  SRT, so yt-dlp saved VTT (its own warning) and the SRT job shows as Missing while the VTT file shows as Mounted:
  upstream behaviour. Play, download and grid view with thumbnails work.
- Without signing in: `/youtube-dl` and `/youtube-dl/ai-connect` redirect to the login page;
  `/youtube-dl/history`, `/status`, `/q`, `/cookies`, `/preferences`, the file, preview and thumbnail URLs of a
  download and the diagnostics URL answer 403; `/youtube-dl/api/v1/*` answers 401. POST to `/youtube-dl/q`,
  `/youtube-dl/rest` (also with a wrong password), history clear and delete-file answer 403; no file was added or
  removed. The `/websocket` upgrade is accepted but the handler closes it at once without a valid session cookie.
- AI Connect: created a token with "Search and queue downloads". The MCP endpoint `http://<LAN IP>:18134/youtube-dl/mcp`
  answers 401 without a token and with a wrong token; with the token `initialize`, `tools/list` (14 tools) and
  `list_library` (returned the downloads) work. Tokens are stored hashed in `state/connections.json`.
- Changing the password: the Password line in `login/admin-password.txt` was edited and the app restarted. The old
  password is refused, the new one works, and a browser session from before the change is no longer accepted (403).
  With an empty Password line the container stops with
  `PlainKit: login/admin-password.txt needs an 'ID: ...' line and a 'Password: ...' line`; restoring the line brings
  it back.
- Reinstall (containers removed and created again with the same data): history (4 items), files, the accepted terms
  and the AI connection are kept; the old MCP token still works.
- Memory about 160 MB; the state folder is a few KB, tmpfs `/tmp` about 30 MB after the updates.

Screenshots (1366x860): `01-downloads.png` (queue and history), `02-library.png` (grid view),
`03-ai-connect.png` (AI Connect / MCP).
