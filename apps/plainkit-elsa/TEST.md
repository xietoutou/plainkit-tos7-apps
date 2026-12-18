# Elsa Workflows 3.11.1 for TOS 7: test report

Package: `plainkit-elsa` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and arm64:

- `elsaworkflows/elsa-server-and-studio-v3:3.11.1`: the official Elsa Workflows image (MIT), published by the Elsa
  Workflows project. It contains the Elsa server and Elsa Studio (ASP.NET Core 10, Blazor) with SQLite.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The app was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The workflow in the
screenshots was made for the test (an HTTP endpoint that answers with a short text).

## Packaging notes

- One container, `plainkit-elsa`, port 18186 to 8080.
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs). The image runs as root by default, nothing in the app needs it.
- Data: `data/` mounted at `/app/App_Data` (the app keeps its lock files there and fails to start if it cannot write
  them), with the SQLite database `elsa.db` (moved there with `ConnectionStrings__Sqlite`, upstream keeps it in
  `/app`) and `.plainkit/`. `login/` holds the sign-in file.
- Sign-in: upstream creates no user unless `DefaultAdminUser` is configured, and refuses to start with its
  published sample token signing key. The start command:
  - writes `login/admin-password.txt` with the user `admin` and a random password when the file is missing, and
    then also makes a new signing key, which signs everyone out;
  - keeps a random 64-byte signing key in `data/.plainkit/signing-key` (made once, kept across restarts) and passes
    it as `Identity__Tokens__SigningKey`;
  - checks the file (a user name of letters, digits and `._@-`, a password of at least 10 characters, otherwise the
    container stops with a message);
  - passes user and password as `DefaultAdminUser__AdminUserName` / `__AdminPassword`, only in the environment of
    the app's own process, not in the container's configuration.
  Upstream creates that user only when it does not exist yet, so a changed password in the file would be ignored.
  Before every start the start command therefore removes the user named in the file, and the one named there at
  the previous start, from the `Users` table (Python's `sqlite3`, part of the image). Upstream then creates the user
  again with the password from the file and the existing `admin` role. Other users made in Identity & access are
  not touched.
- HTTP Endpoint workflows answer under `/workflows/` without sign-in: that is what they are for (other programs
  call them), as upstream intends. Everything under `/elsa/api/` that manages workflows, instances, users and
  roles needs a token.
- Health check: `GET /` answers 200 (Python, the image has no curl).

## Results (x86_64)

- Fresh install: healthy after 15 s (pull excluded). The log shows the PlainKit line about the new password. The
  package's compose file and the tested one are identical (paths aside).
- Without sign-in: `/elsa/api/workflow-definitions`, `/workflow-instances`, `/identity/users`, `/identity/roles`,
  `/descriptors/activities` and `/features/installed` answer 401. (`/elsa/api/package/version` answers the package
  version, other unknown paths answer the Studio page.)
- `admin` / `password` (upstream's development default) is refused. A token re-signed with upstream's sample key
  or its development key is refused (401). Re-signing with this install's key gives the original signature
  (control).
- In the browser at the LAN address: the sign-in page loads, the file password signs in, the dashboard opens. A
  flowchart workflow (HTTP Endpoint `hello` to HTTP Response) was saved and published: `GET /workflows/hello`
  answered "Hello from Elsa on the NAS" twice, both runs are listed as Finished in the instances list and the
  dashboard counts 2 completed. The designer opens the workflow. All requests of the pages go to the NAS address
  only (recorded with Playwright).
- A second user `helper` created through the API can sign in.
- Restart: stop about 1 s (exit 0), healthy again after 7 to 8 s, the token from before, the password and `helper`
  still work.
- Own password written into the file: works after a restart, the old password is refused.
- User renamed to `boss` in the file: `boss` signs in, `admin` is refused (the previous user is removed).
- Invalid file (a 5-character password): the container stops with "PlainKit: login/admin-password.txt needs a User
  line ... and a Password line (at least 10 characters)", and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new password is written, the new password works, the
  old password and the old token are refused (401). `helper` still signs in.
- Process killed from the host: Docker restarted the container and it was healthy again.
- Logs: no password and no signing key.
- Memory: 150 to 230 MB.

## Results (aarch64, QEMU)

- Fresh install: healthy within about a minute under emulation, image arm64.
- Same workflow test: published, `GET /workflows/hello` answered twice, both runs Finished. Anonymous API 401. No
  errors in the log.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-dashboard.png`: dashboard after two runs.
3. `03-workflow-designer.png`: the test workflow in the designer.
4. `04-workflow-instances.png`: the two finished runs.
