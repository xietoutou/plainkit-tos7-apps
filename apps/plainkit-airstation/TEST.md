# Airstation 1.4.1 for TOS 7: test report

Package: `plainkit-airstation` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`cheatsnake/airstation:1.4.1` (the project's own multi-arch image, Airstation: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. Airstation
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The six
tracks in the tests and screenshots are made-up tones generated with FFmpeg (titles like "Morning Tide" and
"Paper Boats", artists "Plain Tones" and "Quiet Circuit"), no real music was used.

## Packaging notes

- One container, `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system, `/tmp` is
  a tmpfs. The database is in `data/` (`/app/storage`), the tracks and stream parts in `music/` (`/app/static`).
  Upstream's relative data paths are kept and the app runs in `/app`, because the stream playlist URLs are built
  from those paths (with absolute paths the stream parts were 404).
- Studio sign-in: upstream does not start without `AIRSTATION_SECRET_KEY` (the password of the studio) and
  `AIRSTATION_JWT_SIGN` (the key that signs the sign-ins, valid 7 days), and its install guide asks users to paste
  them into the compose file. Here the secret key is read from `login/login.txt` at every start (a random 27
  character key is written there when the file is missing, 644) and the signing key is generated once
  (`data/.plainkit/jwt-sign`, 600). Both are passed to the app as environment variables of its process only, they
  are not in the container configuration. When the secret key in the file changes, a new signing key is made, so
  everybody signed in to the studio is signed out, and the log says so.
- The studio page loaded a font from fonts.googleapis.com / fonts.gstatic.com. At each start the studio files are
  copied to `/tmp/studio` (`AIRSTATION_STUDIO_DIR`), the Google Fonts links are removed and the font fallback is
  changed from serif to sans-serif, so the system font is used. The start stops with a message if this ever does
  not apply (a later image with other files).
- Nothing else changed. Airstation has no update check or telemetry. The only remaining request to another host is
  the background picture of the optional player theme "Misty forest" (images.unsplash.com), only when it is chosen.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: secret key written to `login/login.txt`, signing key generated, healthy after about 10 s. Process uid 1000 (`./main` and FFmpeg), CapEff 0, NoNewPrivs 1. Writing to `/app` or `/etc` fails (read-only root). The secret key is not in `docker inspect` | PASS |
| Studio sign-in with the file's key works, a wrong key is 403. Without signing in: the track list, upload, track files (`/static/tracks/`) and station settings are 401. A token with `alg: none` is 401 | PASS |
| Six tracks uploaded (MP3), converted to AAC, library search and sort, live queue, play, shuffle, two playlists with three tracks each, station name, description and location set | PASS |
| Listening without signing in: player page, playback state, history and the HLS stream work, a stream part is 200 `video/mp2t` (AAC 44100 Hz stereo). Two listeners counted | PASS |
| Path traversal on the public stream folder (`/static/tmp/../../storage/storage.db`, plain and encoded): redirect to the cleaned path or 404, the database is not served | PASS |
| Secret key changed in the file, restart: the log says that everybody is signed out, the earlier studio sign-in is 401, the old key is 403, the new key works. Key `short` in the file: the message, the app does not start until the file is fixed. Old key back: works | PASS |
| Browser: player and studio (signed in, all dialogs) contact only the app's host. No outgoing connections from the container while idle | PASS |
| No secret key or signing key in the logs | PASS |
| `docker restart`: answering after 0.9 s, studio sign-in kept, playback continues. `docker kill` then start: 0.8 s. `docker stop` 0.4 s (exit 0). Compose down and up: 1.5 s, data, queue and settings kept, still playing | PASS |
| Memory: about 10 MB while playing (FFmpeg runs only while tracks are converted). Image: about 60 MB download, 155 MB unpacked | PASS |

## aarch64

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation from
a fresh, empty data directory: healthy after 7 s, `uname -m` aarch64, uid 1000, CapEff 0. Wrong key 403, anonymous
track list 401, sign-in with the file's key, two tracks uploaded and converted (slow under emulation), queued and
played, a stream part is 200 `video/mp2t`, the studio has no Google Fonts links, after a restart it is still playing.

## Notes for users

- The player at `http://NAS-IP:18232` is meant for listeners and needs no sign-in: give the address only to the
  people who should listen. The studio is at `http://NAS-IP:18232/studio/`.
- Tracks with the same title (from the file's tags) are added only once.
- `data/.plainkit/jwt-sign` is the sign-in key of the studio: keep it with backups, do not share it.
