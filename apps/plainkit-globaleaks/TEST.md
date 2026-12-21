# GlobaLeaks 5.0.101 for TOS 7: test report

Package: `plainkit-globaleaks` (x86_64 only: the project publishes its image for amd64 only). Image, used unmodified
and pulled from Docker Hub: `globaleaks/globaleaks:v5.0.101` (the project's own image, GlobaLeaks: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers are created and started.
GlobaLeaks was used from another machine through the host's LAN IP over HTTPS with its self-signed certificate, the
way users open it on a NAS. All reports, messages, names and files in the tests and screenshots were made up for
this test.

## Packaging notes

- Two containers from the same image, both `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only
  root file system, `/tmp` and `/run/globaleaks` as tmpfs:
  - `plainkit-globaleaks-init`: on the first start it writes `login/admin-password.txt` (644) with an admin
    account and a recipient account (`admin` and `recipient`, random 23-character passwords), then runs GlobaLeaks'
    setup wizard on a private copy of the server inside the container (no published port). Upstream's wizard is
    open to the first visitor, so an app reachable on the LAN is never open for a stranger to claim. The wizard is
    called the way the web client calls it: the proof-of-work token, and the passwords derived with GlobaLeaks' own
    key derivation (`GCE.derive_key` with the receipt salt). Settings: English, site name GlobaLeaks, admin escrow
    key on (upstream's default), exception reports to the GlobaLeaks developers off, no hostname. Then it idles.
    Later starts do nothing.
  - `plainkit-globaleaks`: upstream's server (Twisted) with its bundled Tor, started as upstream's image starts it.
    HTTPS on 8443 inside, published as 18227. Upstream answers plain HTTP only with a redirect to HTTPS on 443,
    so only the HTTPS port is published. The certificate is GlobaLeaks' self-signed one until an admin uploads
    another in Network, HTTPS.
- GlobaLeaks encrypts each user's private key with a key derived from that user's password, so the login file
  cannot reset a password later. It is used only at the first start: passwords are changed in Preferences, a
  forgotten one is recovered with the Account recovery key or reset by an admin in Users (escrow). The description
  says this.
- The two accounts have no e-mail address at first. With notifications on, GlobaLeaks queues the notification
  mails anyway and retries them against its default mail server every few seconds, failing every time. The helper
  turns e-mail notifications off for both accounts after the wizard. Each user turns them on in Preferences after
  adding an address.
- GlobaLeaks always starts Tor (there is no setting to turn it off in 5.0): Tor connects to the Tor network and
  publishes the site as an onion service. GlobaLeaks also contacts `deb.globaleaks.org` for the update check and
  the Tor exit node list. The default mail server is `mail.globaleaks.org` (run by the project). All of this is
  said in the description.
- Everything else is upstream's default (reports expire after 90 days, outgoing connections not routed through
  Tor, the site reachable without Tor for all roles).

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: the helper writes the login file and runs the wizard privately, then the app is healthy about 11 s after the helper. uid 1000, CapEff 0 in all processes (python3, tor, sh). Writing outside `data/` fails (read-only root) | PASS |
| Anonymous home page: Tor Browser notice with the onion address, Submit a report, access code box. The browser contacts only the app's host | PASS |
| Whistleblower: three reports through the default questionnaire, one with an attachment (the field for it appears after Yes, plus the required description of the evidence). Each gets a 16-digit access code | PASS |
| Recipient (signed in with the file): report list, report page with the answers, the attachment downloaded and decrypted (same content as uploaded), a comment sent | PASS |
| Whistleblower signs in with the access code: sees the recipient's comment and answers it | PASS |
| Admin (signed in with the file): Settings, Users, Questionnaires, Channels, Notifications, Network (HTTPS, Tor), Sites, Audit log, Preferences. The Account recovery key is shown after the password is confirmed (64 characters). The browser contacts only the app's host on all pages | PASS |
| Admin resets the recipient's password in Users (after confirming the admin password): a temporary password is shown, the recipient signs in with it, must set a new one, then opens the reports (escrow works) | PASS |
| Login file with a password too short and the same name twice, fresh install: the helper stops with the message, the app does not start. Fixed file with other names (`boss`, `casehandler`) and passwords, app restarted: setup done with them, both sign in, a wrong password is refused | PASS |
| Password changed in the file after setup, restart: nothing is applied, the old password still works and the new one is refused (as the description says) | PASS |
| E-mail: after a new report and a comment, no mail is queued and the app makes no SMTP connection (notifications off) | PASS |
| No password from the login file in the container logs | PASS |
| Restart of the whole app: healthy after 7 s. `docker kill` then start: answering after 6.1 s (helper after 6.1 s, nothing done again). Both containers started at once (as after a NAS restart): answering after 5.4 s. Compose down and up: answering after 11.8 s, reports and accounts there. `docker stop` 1.2 s and 0.6 s, exit 0 | PASS |
| Connections: during a 150 s watch, Tor relays (ports 443 and 9001) and the incoming browser connections. Upstream's code also fetches `https://deb.globaleaks.org/app/exit-addresses` (Tor exit node list, at start and every 30 minutes) and `https://deb.globaleaks.org/trixie/Packages` (daily update check). The HTTP client runs at start. Nothing else | PASS |
| Memory: GlobaLeaks with Tor about 325 MB, helper 3 MB. Image: about 186 MB download, 516 MB unpacked | PASS |

## Screenshots

`screenshots/`: 01 the home page, 02 a report being filled in, 03 the access code after sending it, 04 the
recipient's report list, 05 a report opened by the recipient, 06 the admin's Users page, 07 the Tor settings.
