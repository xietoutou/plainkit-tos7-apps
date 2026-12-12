# Youtarr 1.97.2 for TOS 7: test report

Package: `plainkit-youtarr` (x86_64 and aarch64: `dialmaster/youtarr:v1.97.2`, `mariadb:11.8.10-noble` and
`alpine:3.25.0` are published for both on Docker Hub). The application image is the upstream project's official
image, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS
(`window.isSecureContext` is false there, and every step below still works).

## Packaging notes

- Three containers: `-secrets` (Alpine, writes random database passwords and the first password of the account
  `admin` to `login/admin-password.txt`, mode 644, readable with File Manager), `-db` (MariaDB 11.8, utf8mb4) and
  Youtarr. All run as `user: 1000:1000`. The Youtarr container has a read-only root filesystem, all capabilities
  dropped and `no-new-privileges`, with `/tmp` as tmpfs. Port 3011 is published as 18120. The database port is not
  published.
- Account. Upstream either asks for a one-time setup token from the container log on the first visit, or takes the
  account from `AUTH_PRESET_USERNAME`/`AUTH_PRESET_PASSWORD`. The preset variables reset the password on every
  start and make the UI say the account is managed by the platform, so this package uses neither. On the first
  start the entrypoint wrapper writes the account `admin` with a bcrypt hash of the password from the file into
  `config/config.json` (mode 640), the same fields the app's own setup writes. Later starts leave the account
  alone, so a password changed in Settings > Account Security stays. Setup mode is never shown.
- Password reset. If `passwordHash` in `config.json` is not a bcrypt hash (for example set to `""`), the next start
  writes the password from the file again. This is described in the app description.
- yt-dlp. The app updates yt-dlp in place (Settings > yt-dlp > Update, or the optional daily auto-update). The image
  keeps yt-dlp in `/opt/yt-dlp`, which is read-only here, so the wrapper copies it to the `tools` folder and puts
  that folder first in `PATH`. The copy is refreshed only when the image brings a different yt-dlp version
  (marker `tools/.image-version`), so an update made in the app survives restarts and a new package version still
  brings its newer yt-dlp.
- `YOUTUBE_OUTPUT_DIR=DockerAppData/plainkit-youtarr/downloads` only sets the folder name that the UI shows as the
  downloads location.
- Healthcheck: `curl /api/health`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. Log: "PlainKit: account admin written to config.json", "Database is ready!", schema validation valid. `id` is `uid=1000`, writing to `/app` fails (read-only). Listening port in the container: 3011 |
| Sign-in | from the LAN IP: wrong password "Invalid username or password" (401). `admin` with the password file: 200, the session survives a page reload. `/setup/status` answers `requiresSetup: false`, and `POST /setup/create-auth` is refused (401) |
| Anonymous access | the API (`/getVideos`, `/getchannels`, `/getconfig`, `/api/keys`, `/api/logs/download`, `/api/videos/<id>/stream`, `/auth/sessions` and others) answers 403 "No token provided". Open without sign-in: `/api/health`, `/api/db-status`, `/setup/status` and the version number. `config.json`, the downloads and the database are not served over HTTP (unknown paths return the web app page) |
| Manual download | Downloads > Manual Download, paste the link of "Me at the zoo", Download Videos (screenshot 03): the job finishes, `downloads/jawed/jawed - Me at the zoo - jNQXAC9IVRw/` holds the mp4, the NFO file and the thumbnail, and `downloads/jawed/poster.jpg` the channel poster. The video is listed in the Videos page (screenshot 01) and its stream answers 206 `video/mp4` with range requests |
| Delete | a second downloaded video deleted in the Videos page: the files are removed from disk and the library shows 1 video |
| Channels | channel `@jawed` added and saved with its video tab (screenshot 02) |
| yt-dlp update | Settings > yt-dlp shows 2026.11.23 and the newer 2026.12.06 (screenshot 04). Update: "Updated to 2026.12.06". After a container restart `tools/yt-dlp --version` is still 2026.12.06, the image copy in `/opt` is unchanged |
| Password change | Settings > Account Security > Change Password: after a restart the old password answers 401 and the new one 200 |
| Password reset | `passwordHash` set to `""` in `config.json`, restart: the log shows "account admin written", the changed password answers 401, the password file 200, and `config.json` is still valid JSON with the other settings kept |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds. The changed password still works (the file password does not overwrite it), the video, its files and the channel are unchanged, the updated yt-dlp is kept |
| Clean reinstall | the final compose file was installed once more from empty folders: healthy, password file login 200 |
| Memory | about 100 MB for Youtarr and 140 MB for MariaDB at rest. Image size: about 1 GB for `dialmaster/youtarr` |
| Logs | no ERROR lines in normal operation (only the expected 401 warnings of the wrong-password tests) |
| Outbound requests | server: YouTube (the downloads themselves, through yt-dlp), GitHub (yt-dlp releases, only when checking for or installing a yt-dlp update) and Docker Hub tags of `dialmaster/youtarr` (new-version notice). Plex, Jellyfin, Emby, SponsorBlock and notifications are only contacted when set up. Browser: none (checked on Videos, Channels & Playlists, Downloads, Settings and Requests) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in as `admin` with the password file (which keeps only the
  first password), the password reset through `config.json`, where downloads are saved, that automatic channel
  downloads are off until turned on in Settings, how to update yt-dlp, disk space, and backing up the app folder.
- Content: the description asks users to download only videos they have the right to save. The test downloads used
  "Me at the zoo", the first video uploaded to YouTube.
- Trademark: YouTube is a trademark of Google LLC. The package says it is not affiliated with or endorsed by Google
  or YouTube (description, `auth`), and uses its own icon instead of the Youtarr logo or a YouTube logo.
- Data: `DockerAppData/plainkit-youtarr` (`downloads`, `config`, `db`, `jobs`, `images`, `tools`, `secrets`,
  `login`).
- License: ISC (`LICENSE` in the upstream repository).
- Icon: drawn for this package (a video frame with a download arrow), 6 elements, 0.6 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
