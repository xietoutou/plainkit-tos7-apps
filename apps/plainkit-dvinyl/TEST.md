# DVinyl 4.0.1 for TOS 7: test report

Package: `plainkit-dvinyl` (x86_64 and aarch64). Images: `kyonew/dvinyl:4.0.1` (the upstream project's official
multi-arch image on Docker Hub, unmodified) and `alpine:3.25.0` (Docker official image).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Two containers, both `user: 1000:1000`, read-only root filesystem, all capabilities dropped, `no-new-privileges`:
  - `plainkit-dvinyl-secrets` (alpine): on the first start writes the JWT and session keys to `secrets/`
    (mode 600), a random setup token to `login/setup-token.txt` (mode 644, readable with File Manager) and a
    commented `config/keys.env` with empty entries for the optional metadata API keys, then idles.
  - `plainkit-dvinyl`: exports `PASSJWT`, `SESSION_SECRET` and `SETUP_TOKEN` from those files, reads
    `config/keys.env` (only the seven known key names, whitespace and CR trimmed, empty values skipped), then runs
    the upstream start command `node --import tsx app.ts` unchanged. `/tmp` is a tmpfs and `HOME` points to it.
    Healthcheck: `wget` on `http://127.0.0.1:3099/login`.
- Setup token: upstream lets whoever opens `/setup` first create the administrator unless `SETUP_TOKEN` is set
  (`core/setupToken.ts`). The package always sets a random one, so on a NAS nobody else on the network can take the
  instance before the owner. After the first account exists the setup page is closed and the token no longer matters.
- `PROD=false`: with `PROD=true` upstream marks cookies `Secure`, which browsers drop on `http://NAS-IP:18110`. The
  sign-in cookie is a JWT signed with the generated `PASSJWT`, the session store only holds UI state, so the log
  line about express-session's MemoryStore is expected.
- Memory after the tests: about 173 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | both containers healthy about 10 seconds after start; `id` in the app container is `uid=1000 gid=1000`; writing to the root filesystem fails; all data files are owned by 1000 |
| First-run setup | `/setup` asks for the setup token (screenshot 01). A wrong token returns 403 "Wrong setup token"; the token from `login/setup-token.txt` creates the administrator and opens the dashboard. Afterwards `/setup` redirects to `/login` |
| Sign-in | the administrator signs in with the chosen password |
| Records | added a record by hand (title, artist, year, label, genre) with an uploaded cover, stored as WebP in `uploads/items/`; it shows in the collection (screenshot 02) |
| Books module | off by default; turned on in Admin, then a search for "The Hobbit" returned 24 results from Open Library without any key (screenshot 03) |
| API keys file | with `DISCOGS_TOKEN=  value  ` and `TMDB_API_KEY=value\r` in `config/keys.env`, a restart exports both trimmed; with the empty template nothing is exported |
| Invite | Admin > Members > Invite links with the role Editor returns a link that uses the browser's address (`http://<LAN-IP>:18110/join/...`), screenshot 04 |
| Second user | "Mali" joined with the invite link, is listed as Editor and sees the shared record; `/admin` and `/admin/instance` redirect Mali to `/dashboard` |
| Uninstall + reinstall (data kept) | the administrator signs in with the same password, the record and cover are still there, Members shows both users, no restarts |
| Outbound requests | the server asks `freeipapi.com` for the country of sign-ins from public IP addresses (private addresses are skipped), and the sign-in log in Admin shows flags from `flagcdn.com` in the browser. Metadata lookups go to the services the user turns on (Open Library, Discogs, TMDB and others). The update check (GitHub) is off by default. All are listed in the description. |

## Notes for users and reviewers

- The description (`important`) explains:
  - the first-run page and where the setup token is (`login/setup-token.txt`);
  - that media types are modules turned on in Admin;
  - which metadata services need free API keys, that they go in `config/keys.env` followed by a restart, and the
    upstream guide `docs/api-keys.md`;
  - invite links in Admin > Members;
  - the outbound requests above, and that the camera barcode scanner and installing the app on a phone need HTTPS;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access.
- Data: `DockerAppData/plainkit-dvinyl` (`data`, `uploads`, `config`, `login`, `secrets`).
- License: MIT. The icon is the upstream DVinyl logo (`src/public/ressources/icone-512.png`) traced to SVG in its
  original colours and simplified to fit the store icon limits (39 elements, 21 KB): the smooth gradients become flat
  colour bands.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
