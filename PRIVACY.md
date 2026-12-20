# Privacy Policy

Last updated: 2026-12-15

This policy covers every app package published by PlainKit in this repository
(https://github.com/xietoutou/plainkit-tos7-apps) for the TerraMaster TOS 7 App Center.

## Who we are

PlainKit packages open-source applications for TOS 7. Each package runs the unmodified upstream
application from its Docker Hub image and adds only the TOS 7 packaging files (`config.ini`, language
file, icon, `docker-compose.yml`). PlainKit runs no servers for these packages. We receive no data from
your NAS and do not have access to it.

## What data is stored and where

- Everything you enter in an app stays on your own NAS, under
  `/Volume<N>/DockerAppData/<app-id>/`. This includes accounts, settings, uploaded files and
  application logs.
- Some packages create a `login` sub-folder there with the generated administrator password, and
  a `secrets` sub-folder with generated database passwords. Each package keeps these files only
  as long as it needs them.
- The packaging files add no analytics, telemetry, tracking or advertising code.

## Third-party sharing

- PlainKit shares no data with third parties. We do not sell data, and we cannot share it because
  we never receive it.
- Installing an app downloads its images from Docker Hub (hub.docker.com). Docker Hub's own
  privacy policy applies to that download.
- Some applications contact outside services as part of what they do, for example map tiles,
  update checks, link previews, or an e-mail (SMTP) server or online account that you set up
  yourself. Each app's description and its README in this repository name the services we know of.
  The upstream project's own privacy policy, where it has one, also applies.

## Retention

Data stays on your NAS until you delete it. Uninstalling an app removes its containers but keeps
its data folder, so a reinstall can continue where you left off. Container logs are removed together
with the containers. Logs that an app writes to its data folder stay there until you delete them.

## Deletion

To delete all data of an app, uninstall the app in the App Center, then delete the folder
`/Volume<N>/DockerAppData/<app-id>/` in File Manager. You can delete single records inside the app at
any time.

## Your rights

All of the data is on a device that you control. You can see, export, correct and delete it at any
time without asking anyone. PlainKit holds no copy of your data, so there is nothing for us to give
you, correct or erase on our side.

## Security measures

- Every container runs as the non-root user `1000:1000`, without privileged mode, without added
  Linux capabilities and without host networking. One exception: the Goploy app container starts as
  root only to add that user to `/etc/passwd` (its ssh client needs it), keeping only the SETUID and
  SETGID capabilities for that step, then switches to `1000:1000` before Goploy starts.
- There are no default passwords. Administrator and database passwords are generated at random on
  the first start and stored only in the app's data folder on your NAS.
- Images are pinned to fixed upstream versions from Docker Hub.
- The web pages use plain HTTP and are meant for a trusted local network. For access from outside,
  use the TOS reverse proxy with HTTPS or a VPN. Change any initial password after you first sign in.

## Changes and contact

We publish changes to this policy in this file and list them in the repository history.
For questions about this policy or about a package, open an issue:
https://github.com/xietoutou/plainkit-tos7-apps/issues
