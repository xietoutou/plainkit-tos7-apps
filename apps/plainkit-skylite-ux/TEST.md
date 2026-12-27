# Skylite UX 2026.12.0 for TOS 7: test report

Package: `plainkit-skylite-ux` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub:
`wetzel402/skylite-ux:2026.12.0` (the project's own image, Skylite UX: AGPL-3.0), `postgres:16.16-alpine3.25` and
`alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
Skylite UX was used from a browser outside the Docker host's network, through the published port over plain HTTP.
The family, events and lists were made up for this test.

## Packaging notes

- Three containers: `secrets` (makes the random database password once, then idles), PostgreSQL and the app
  (Nuxt server on port 3000, published as 18252). Only the app has a published port.
- Upstream's compose file uses the database password `password`. Here it is random (`secrets/db_password`, 600)
  and put into `DATABASE_URL` inside the start command, so it does not show in `docker inspect`.
- Upstream sets the time zone of the calendar with an environment variable (default `America/Chicago`). Here it is
  read at each start from `config/timezone.txt` (written as `UTC` on the first start), so it can be changed with
  File Manager. An unknown name stops the start with a message in the log.
- Upstream's start command runs `npx prisma migrate deploy`. Here the installed `prisma` is called directly, with
  its update check and the npm update notifier off and its cache in `/tmp`.
- All containers run as `1000:1000` with all capabilities dropped and `no-new-privileges`. The app and `secrets`
  have a read-only root file system (the app writes only to a `/tmp` tmpfs).
- Upstream has no sign-in. The description says so and asks to keep the app inside the home network.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all three containers healthy in about 40 s (database migrations on the first start), later starts in about 9 s. Every process uid 1000, CapEff 0, no privileged mode, no host network. Writing to `/app` and `/usr` fails | PASS |
| Settings, Users, Add User in the browser (name and email): saved, shown with its color. Three more members, eight to-dos, two shopping lists and six events added through the app's API | PASS |
| Calendar week view: events with the members' initials, an all-day event. New event in the browser (title, location, one member): saved and shown | PASS |
| To-do lists by member with priority and due date. Shopping lists: item added in the browser (Tomatoes, 6), Milk ticked, both saved | PASS |
| `config/timezone.txt` set to `Mars/Olympus`: the app stops with "config/timezone.txt has an unknown time zone". Set to `Europe/Berlin` (with Windows line end): healthy again, an event at 16:00 UTC shows at 5:00 PM | PASS |
| `docker stop`: app 0.6 s, database 0.6 s, secrets 0.5 s, all exit 0. App killed, then started: answers after 1 s. compose down and up: members, list items, time zone and database password unchanged | PASS |
| No database password in the logs or in `docker inspect` | PASS |
| Browser: only the app's host, and `ui-avatars.com` for pictures of members without their own picture address (the name is sent). Fonts come from the app. Containers: no outside connections during a 120 s watch with a restart | PASS |
| Phone sized window (390 x 844): to-do lists with the bottom dock | PASS |
| Meal planner without an integration: shows the hint to add Mealie or Tandoor | PASS |
| Memory: app about 75 MB, database 40 MB. Images: about 760 MB (Skylite UX) + 310 MB (PostgreSQL) + 8 MB (Alpine) | PASS |

## Results (aarch64)

Same package with the arm64 images, run on the x86_64 host under QEMU user emulation.

| Test | Result |
|---|---|
| All three containers run arm64 code (`uname -m` aarch64), every process uid 1000, CapEff 0 | PASS |
| Fresh install: migrations applied, all containers healthy (under emulation in less than 3 minutes) | PASS |
| Member and shopping list created, read back, shown in the browser on the Shopping Lists and Settings pages | PASS |

## Notes for users

- There is no sign-in. Anyone who can reach port 18252 can see and change everything, including the API keys and
  calendar addresses entered in Settings, Integrations. Keep the port inside the home network.
- Write the time zone into `config/timezone.txt` (for example `Europe/Berlin`) and restart the app. Until then
  events are shown in UTC.
- Pictures of family members come from `ui-avatars.com` unless you paste your own picture address.
- Google Calendar needs your own Google OAuth client. Mealie and Tandoor need their address and an API key.
