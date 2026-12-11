# Wishlist 0.70.0 for TOS 7: test report

Package: `plainkit-wishlist` (x86_64 and aarch64). Images: `cmintey/wishlist:v0.70.0` (the upstream project's
official multi-arch image on Docker Hub, unmodified) and `alpine:3.25.0` (Docker official image).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Two containers, both `user: 1000:1000`, read-only root filesystem, all capabilities dropped, `no-new-privileges`:
  - `plainkit-wishlist-secrets` (alpine): on the first start writes a random password for the administrator to
    `login/admin-password.txt` (mode 644, readable with File Manager), then idles.
  - `plainkit-wishlist`: the upstream entrypoint unchanged (Caddy on port 3280 in front of the Node server,
    `prisma migrate deploy`, seed and patches, then the server). `/tmp` is a tmpfs and `HOME`/`XDG_*` point to it.
    Healthcheck: `node -e fetch('http://127.0.0.1:3280/login')` (the image has no curl or wget).
- `ORIGIN` is left unset on purpose. Upstream's entrypoint sets `PROTOCOL_HEADER`/`HOST_HEADER` to the
  `X-Forwarded-*` headers that the bundled Caddy fills from the request, so the app derives its address from what the
  browser used. Sign-in, form posts (SvelteKit's same-origin check), invite links and live updates work at
  `http://NAS-IP:18109` without a fixed address. Session cookies are not marked `Secure` because the address is not
  https.
- First administrator: upstream makes the first account that signs up the administrator and leaves open sign-up on.
  On a NAS anyone on the network could take the instance before the owner. The wrapper therefore does this on the
  first start, before anyone can use the app:
  1. waits until the app answers, then checks that `/setup-wizard` still returns 200 (it redirects once any user
     exists, so nothing is done on an existing database);
  2. signs up `admin` / `admin@wishlist.local` with the generated password through the app's own sign-up form action,
     so upstream code creates the user, the group membership and the default list;
  3. turns open sign-up off (`system_config` key `enableSignup` = `false`, the same row the Settings page writes) with
     `prisma db execute`;
  4. writes `data/.plainkit-setup-done` so later starts skip all of this.
  The log shows `plainkit: administrator admin created` and `plainkit: open sign-up turned off`. The setting stays
  editable in Administration > Settings.
- Memory after the tests: about 145 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | both containers healthy about 40 seconds after the first start (migrations), about 10 seconds on later starts; `id` in the app container is `uid=1000 gid=1000`; writing to the root filesystem fails; all data files are owned by 1000 |
| Sign-in | `admin` with the password from `login/admin-password.txt` signs in (screenshot 01); a wrong password shows "Invalid credentials!" |
| Open sign-up | `/signup` without an invite returns 401 "This instance is invite only" |
| Wishes | added two items to the admin's list in the UI: name, price, Markdown note, Most wanted, then a third with an uploaded picture (stored in `uploads/`, served from `/api/assets/`) |
| Invite | Administration > Users > Invite User with the group selected returns an invite link that uses the browser's address (`http://<LAN-IP>:18109/signup?token=...`), screenshot 03 |
| Second user | "Nok" signed up with the invite link, sees the admin's list (screenshot 02), claimed the headphones, and sees them under My Claims (screenshot 04) |
| Surprise kept | the admin's own list does not show the claim |
| Live updates | with Nok's browser on the admin's list, an item the admin added appeared there within a second without reloading (server-sent events through Caddy) |
| Uninstall + reinstall (data kept) | the admin signs in with the same password, all five items with pictures, the user Nok and the claim are still there, open sign-up is still off; the first-start setup did not run again |
| Outbound requests | the browser loads the app's icons from Iconify (`code.iconify.design`, `api.iconify.design`), set in upstream's `app.html`. When a product link is pasted, the server fetches that page to read its name, price and picture. Both are listed in the description. No telemetry or update check. |

## Notes for users and reviewers

- The description (`important`) explains:
  - signing in with `admin` and the password from `login/admin-password.txt`, and changing it under Account;
  - that open sign-up is off, and how to invite family and friends with an invite link (one sign-up per link);
  - that email invites and password-reset emails need SMTP settings;
  - the outbound requests above, and that icons are missing without internet access;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access.
- Data: `DockerAppData/plainkit-wishlist` (`data`, `uploads`, `login`).
- License: MIT. The icon is the upstream Wishlist logo (`static/android-chrome-512x512.png`), a watercolour PNG,
  traced to SVG in its original colours and simplified to fit the store icon limits (8 elements, 45 KB): strokes are
  slightly bolder and the scribbled lines are shorter.
- Package revision 0.70.0.1: same app and compose as 0.70.0; only the icon changed, because the first upload's traced
  icon was over the store's 50 KB / 50-element limit.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
