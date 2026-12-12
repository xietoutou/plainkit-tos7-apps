# Tamari 1.7.4 for TOS 7: test report

Package: `plainkit-tamari` (x86_64 and aarch64: `alexbates/tamari:1.7.4` and `busybox:1.37.0-musl` are published for
both on Docker Hub). The application image is the official Tamari image (GPL-3.0), unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Two containers, both with `user: 1000:1000` (the image runs as root by default), a read-only root filesystem, all
  capabilities dropped and `no-new-privileges`: `-secrets` (busybox; writes a random first password for
  `admin@tamari.example`, owner-only, plus `login/admin-password.txt`, mode 644, readable with File Manager) and
  Tamari (port 4888 as 18133). Tamari creates and keeps its own session and token keys in `appdata/secrets`, so the
  package does not set `SECRET_KEY`. `/tmp` and `/logs` are tmpfs (the app writes a rotating log file to `/logs`).
- Start script: the same steps as the image's `boot.sh` (`flask db init` on the first start, `flask db migrate`,
  `flask db upgrade`, copying the 27 default recipe pictures into `appdata/recipe-photos` without overwriting), then
  gunicorn. It runs 2 workers instead of the image's 4: memory went from 409 MB to 202 MB, and a household recipe app
  does not need more.
- Accounts: Tamari has open registration by default. The package sets `REG_DISABLED=True`, and creates the first
  account `admin@tamari.example` on the first start the way the register route does it (user row with the default
  preferences, the categories Miscellaneous, Entrees and Sides, and the shopping list Miscellaneous). The `.example`
  domain is used because e-mail fields are validated. To let someone else sign up, the user creates an empty file
  `allow-sign-up` in the login folder and restarts the app (log: `PlainKit: sign-up is open ...`), then deletes it
  and restarts again. Tamari sends no e-mail, so its "forgot password" link cannot work; the description says so.
- Password reset: an empty file `reset-admin-password` in the login folder makes the next start set the password of
  `admin@tamari.example` back to the one in `login/admin-password.txt`; the file is then removed.
- Outbound connections, written in the description: the Explore pages show pictures from the recipe websites, and
  opening or saving an Explore recipe or using Autofill From URL makes the server download that page and its photo.
  Every page loads moment.js from cdnjs.cloudflare.com (flask-moment). The barcode scanner (browser JavaScript) needs
  the camera, which browsers allow only over HTTPS, and looks products up at world.openfoodfacts.org and
  api.upcitemdb.com. The optional REST API stays off (upstream default).

## Results

- Fresh install: healthy in 15 s, log `PlainKit: created the account admin@tamari.example`. Sign-in with the password
  from `login/admin-password.txt` works over plain HTTP from another machine (`isSecureContext` is false, nothing on
  the pages needs it apart from the barcode camera).
- Recipes: added a recipe "Mango Lassi" with an uploaded photo ("The recipe has been added"); it shows in My Recipes
  with its picture. Opened an Explore recipe (americastestkitchen); the server fetched it and saved it to My Recipes
  with its photo downloaded into `appdata/recipe-photos`.
- Shopping list: "Add Items to Shopping List" put 6 ingredients into the list Miscellaneous. Meal planner: the recipe
  scheduled for 2026-12-13 shows in the calendar.
- Print page works, and `/recipe/<id>/pdf` returns 200 `application/pdf` (8440 bytes, starts with `%PDF-`) with the
  read-only root filesystem.
- Without signing in: `/`, `/my-recipes/all`, `/shopping-lists`, `/meal-planner/calendar` and
  `/account/preferences` redirect to the login page; a private `/recipe/...` page and a private
  `/recipe-photos/<file>` answer 404. `/explore` (the built-in public recipe list) and the `/api` documentation page
  are public, as upstream. `/register` shows "Registration is disabled." with no form; an attempted sign-up could
  not log in afterwards (the server also refuses the POST while `REG_DISABLED` is on).
- Sign-up file: with `allow-sign-up` present a second user registered ("You have been registered!"); after deleting
  it and restarting, `/register` is closed again. The second user gets 404 for the admin's private recipe and its
  photo, and their own lists and meal planner do not contain it.
- Make Public: the recipe page and its photo then open without signing in (200); another private photo stays 404.
- Password change on `/account/preferences` ("Your changes have been saved."): the old password is refused, the new
  one works.
- Reset file: log `PlainKit: the password of admin@tamari.example was reset ...`, the password from the file works,
  the changed one is refused, the file is removed.
- Reinstall (containers removed and created again with the same data): all data kept, sign-in works; on restart the
  migration step logs "No changes in schema detected" and keeps a single migration version file.
- Size: `appdata` 3.3 MB after the tests; memory about 200 MB.

Screenshots (1366x860): `01-recipes.png` (My Recipes), `02-recipe.png` (a recipe), `03-explore.png` (Explore),
`04-shopping.png` (shopping list).
