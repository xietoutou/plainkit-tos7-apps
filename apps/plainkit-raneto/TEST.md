# Raneto 0.18.1 for TOS 7: test report

Package: `plainkit-raneto` (x86_64 and aarch64: `raneto/raneto:0.18.1`, the image published by the Raneto project
on Docker Hub for both). The image is used unmodified (Raneto: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container, `user: 1000:1000` (the image's `node` user), read-only root filesystem, all capabilities dropped,
  `no-new-privileges`, `/tmp` as tmpfs. Port 8080 inside, published as 18143.
- Upstream configuration (`config/config.js` in the image) has two editor accounts `admin` and `admin2` with the
  password `password`, takes the session secret from an environment variable, and keeps pages and sessions inside
  the program folder. It is not changed. A small start file imports it and Raneto's app module and overrides:
  - pages: `/content/pages` (volume). On the first start the image's example documentation is copied there, and an
    empty `images` folder is created.
  - one editor account with the user name and password from `login/admin-password.txt`. On the first start the
    file is created with `admin` and a random 20-character password (mode 644, readable with File Manager). The
    start file refuses to run if the file has no user or a password shorter than 8 characters.
  - session secret: 64 random hex characters in `config/secret` (owner-only), created on the first start.
  - `config/settings.json`, created on the first start with the site title, copyright, locale, date format,
    `authentication_for_read`, `allow_editing` and `table_of_contents`, and merged over the upstream settings.
    Login for editing stays required and Google login off whatever the file says.
  - sessions: in `/tmp/sessions` (the working directory is `/tmp`), so a restart signs everyone out.
- Plain HTTP on the LAN. With `NODE_ENV=production` Raneto marks its session cookie `Secure`, so the browser would
  never send it back over HTTP and the login could not work. The start file builds the app with that flag off and
  then runs it with Express in production mode. Helmet's content security policy also contains
  `upgrade-insecure-requests`, which makes the browser fetch the theme's styles and scripts over HTTPS. The start
  file removes that one directive, and the `Strict-Transport-Security` header, from the responses. The rest of the
  policy (scripts only from the site, a nonce for styles, no frames) and the other Helmet headers are kept.
- Changing the password: Raneto has no form for it. The description says to edit the line in the file and restart.
- Outbound connections: none seen in the browser. The editor and its preview come from the image.

## Results

- Fresh install: healthy about 10 s after start, the container runs as uid 1000. Log:
  `PlainKit: copied the example pages to the content folder` and
  `PlainKit: Raneto listening on port 8080, editor account admin`.
- Over plain HTTP from another machine (`isSecureContext` false in the browser):
  - Pages are readable without signing in, with the theme's styles and the side menu. No console errors except
    Chromium's note that `Cross-Origin-Opener-Policy` is ignored on HTTP.
  - Login at `/login` with `admin` and the file password works, the user menu shows ADMIN. The response headers
    have no `upgrade-insecure-requests` and no HSTS.
  - Editing "Getting Started" in the browser editor (CodeMirror with live preview) and saving: the Markdown file in
    the content volume has the new text, with its metadata block kept. The page shows it after a reload.
  - A new category from "Add category" made the folder `home-network`, a new page from the + button made
    `Router-setup.md`. New files are created with mode 644 and folders with 755 (umask 022), owned by 1000.
  - Search for "RAID" finds the edited page with the word highlighted.
  - A picture put into `content/pages/images` is served at `/images/<name>` (200, image/png).
- Without signing in: `POST /rn-edit`, `/rn-add-page`, `/rn-delete`, `/rn-add-category` and `GET /news/edit`
  redirect to the login page and change nothing (file contents and folder list checked). A login with the upstream
  default `admin` / `password` is refused. `/images/../../config/secret` answers 404.
- Settings: with `site_title` set to "Home Wiki" and `authentication_for_read` set to true in `settings.json` and a
  restart, pages, the home page, `/sitemap.xml` and `/images/` redirect to the login page, and after signing in the
  title is "Home Wiki".
- Password change: the Password line in the file was changed and the app restarted. The new password works, the
  old one is refused.
- Reinstall (container removed and created again with the same data): the edited page and the settings are kept,
  the example pages are not copied again.
- Memory: about 56 MB. The data folders are under 200 KB after install.

Screenshots (1366x860): `01-page.png` (an edited page, signed in), `02-editor.png` (the editor with live preview),
`03-search.png` (search results).
