# Excaliself 0.18.0 for TOS 7: test report

Package: `plainkit-excaliself` (x86_64 and aarch64: `maciekzygmunt/excaliself:0.18.0`, the official Excaliself
image published by the project on Docker Hub for amd64 and arm64, with `postgres:17.12-alpine3.25`,
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24` and `alpine:3.25.0`). The images are used unmodified
(Excaliself: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Excaliself was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS, with two browsers (the
admin and an invited member). The drawings in the screenshots were made for the test.

## Packaging notes

- All four containers run as `1000:1000`. Excaliself, nginx and the secrets service have a read-only root file
  system (`/tmp` is a tmpfs), drop all capabilities and set `no-new-privileges`. Only nginx is published (port
  18171), PostgreSQL and the app port 3000 stay on the internal network.
- Secrets: the `secrets` service generates the PostgreSQL password and `BETTER_AUTH_SECRET` (signs sessions) on
  first start, mode 600.
- First account: upstream lets the first visitor of `/setup` create the admin, so whoever opens the page first
  would own the instance. On first start a background step (double fork, plain node script in the image) waits for
  `/api/health`, creates `admin@excaliself.local` with a random password through the same setup server function
  the page calls (its id is looked up in the app's own server-function table, not hard-coded) and writes email and
  password to `login/admin-password.txt` (mode 644). It does nothing once the file exists, and upstream refuses
  setup once any account exists, so it never touches an existing admin.
- nginx in front: the app compares the Origin header of sign-in requests with `BASE_URL`, and server functions and
  WebSockets with `Sec-Fetch-Site`, which browsers send only to https or localhost pages. Without help it would
  only work at one fixed address. For same-origin requests only (the Origin equals the address the page was opened
  at, scheme taken from `X-Forwarded-Proto` when a reverse proxy sends it) nginx sets Origin to `BASE_URL` and
  `Sec-Fetch-Site` to `same-origin`. Requests from other sites keep their own headers and are refused by the app.
- `BASE_URL` is `http://excaliself.internal` unless `config/base-url.txt` (created empty) holds a valid
  `http(s)://host[:port]` address. It is needed only for single sign-on and the OAuth sign-in of AI assistants,
  which show it to the identity provider.
- WebSockets (live collaboration and list updates) go through nginx with Upgrade headers and a one hour read
  timeout. Request bodies up to 64 MB for pasted images and imports.
- Health checks: app `GET /api/health`, nginx `GET /api/health` through the proxy, PostgreSQL `pg_isready`.

## Results (x86_64)

- Fresh install: all four containers healthy in 10 s, migrations applied, `login/admin-password.txt` written a
  few seconds later. Processes in the app and nginx containers: uid 1000.
- Sign-in at `http://<LAN IP>:18171` with the file password works. Sign-up without invite is refused
  (invite-only).
- Invites: Settings > Invites > Generate link, then Copy works over plain HTTP (the app falls back from the
  Clipboard API to a copy command), the link `/invite?token=...` opened in a second browser shows the invite, the
  member chooses email and password and lands in the app. Settings > Members lists both accounts.
- Drawing: rectangles, ellipses, diamonds, arrows and text, auto-saved, all there after reload. A PNG inserted with
  the image tool is stored and shown after reload. (The browser console logs that `crypto.subtle` is missing on an
  http page, Excalidraw catches it and uses a random file id, the image works.)
- Live collaboration in a Team drawing: shapes drawn by the admin appear in the member's browser within about a
  second and the other way round, with the other person's named cursor. Gallery previews update.
- Cross-site checks through nginx: sign-in with a foreign Origin 403, creating a drawing through a server function
  with a foreign Origin 403 (with or without `Sec-Fetch-Site: cross-site`), same-origin 200. Behind a simulated
  https reverse proxy (`X-Forwarded-Proto: https`, Origin https) sign-in and server functions work, a foreign
  Origin with the same header is still 403, an https Origin without the proxy header is 403.
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): healthy in 6 s each time, sign-in
  works, the password file is unchanged, drawings, images and both accounts are kept.
- Memory after the browser tests: app about 75 MB, PostgreSQL about 30 MB, nginx under 3 MB, secrets service
  under 1 MB (more with many open drawings, so the description says about 150 MB).
- No browser requests left the NAS while using sign-in, invites, the gallery, the editor (fonts are served by the
  app), collaboration and settings.

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- All images resolved to arm64 (`uname -m` aarch64 in the container). All four containers healthy after 10 s,
  `login/admin-password.txt` written.
- Sign-in 200, foreign Origin 403. In the browser: invite link, member registration, three drawings with shapes,
  arrows and text, and live collaboration with the member's cursor, all as on x86_64.

## Outside services

- No analytics or telemetry.
- Only when used: websites embedded in a drawing load from their own sites, Browse libraries opens
  libraries.excalidraw.com, the Excalidraw+ import calls api.excalidraw.com with the user's API key.
- Single sign-on (Google, Microsoft Entra ID, OIDC) is not configured by the package.

## Notes for users

- Sign in as `admin@excaliself.local` with the password from `login/admin-password.txt`, change it under
  Settings > Account (the file keeps the first password).
- Invite people under Settings > Invites. Admins can create password reset links under Settings > Members.
- For single sign-on or AI assistants that sign in with OAuth, write the address you open Excaliself at into
  `config/base-url.txt` and restart. Personal access tokens for AI assistants work without it.
