# Nacos 3.3.1 for TOS 7: test report

Package: `plainkit-nacos` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and arm64:

- `nacos/nacos-server:v3.3.1-slim`: the official Nacos server image (Apache-2.0), built by the Nacos project from
  https://github.com/nacos-group/nacos-docker. It contains the Nacos server and console (Java 17) with the embedded
  Derby database.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The console was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The configurations and
services in the screenshots were made for the test.

## Packaging notes

- One container, `plainkit-nacos`, in standalone mode. Ports: 18188 to 8080 (web console), 18848 to 8848 (server
  API) and 19848 to 9848 (gRPC, which Nacos clients always reach at the server port plus 1000).
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs with exec, because RocksDB unpacks its native library there). The image runs as root by
  default, nothing in the app needs it. The Tomcat work folder is moved to `/tmp/tomcat`, the Derby log to `logs/`.
- Memory: the image defaults to a 1 GB heap. Here `-Xms256m -Xmx512m` with limits on metaspace, code cache and direct
  memory.
- `hostname: plainkit-nacos` and `PREFER_HOST_MODE=hostname`: Nacos stores its own address in the Raft state
  (`data/protocol`). With the container IP, a recreated container with another IP can no longer elect a leader and
  persistent services fail. With the host name it stays the same.
- Sign-in: upstream refuses to start without `NACOS_AUTH_TOKEN` and a server identity, and lets the first visitor
  choose the password of the admin user `nacos`. The start command:
  - keeps a random server identity and a random token key in `data/.plainkit` and exports them only to the app's
    own process (not in the container configuration);
  - writes `login/admin-password.txt` with the user `nacos` and a random password when the file is missing, and then
    also makes a new token key, which signs everyone out;
  - checks the file (a Password line of at least 10 characters, otherwise the container stops with a message);
  - when the password in the file is new or changed (a hash is kept in `data/.plainkit/applied`): starts Nacos once
    with `--server.address=127.0.0.1 --nacos.console.address=127.0.0.1`, so the web ports are not reachable from
    outside, creates the admin through `/v3/auth/user/admin` (first start) or sets its password through the
    server identity, stops it, then starts Nacos normally. The ports stay the same, so the Raft state is not
    touched.
- Health check: `GET /v3/console/health/readiness` on the console, addressed by the host name: while the password
  is applied Nacos listens on 127.0.0.1 only, so the container is not reported healthy before the real start.

## Results (x86_64)

- Fresh install: healthy after 50 s (pull excluded, with the password step). The log shows the PlainKit lines about
  the new password and that it was applied. The package's compose file and the tested one are identical (paths
  aside).
- With the options of the password step the web ports 8080 and 8848 listen on 127.0.0.1 only (checked in
  `/proc/net/tcp6` of a test container started with the same options), requests to the container address get no
  answer.
- Without sign-in: the config list of the admin API and of the console answer 401. Creating the admin through
  `/v3/auth/user/admin` (server and console port) answers 409 "have admin user". `nacos`/`nacos` is refused. A
  request with a wrong identity header is refused.
- The file password signs in on the server API and the console. Configurations published through the API are read
  back with a token and refused without one. Persistent service instances register and are checked healthy.
- In the browser at the LAN address: sign-in page, configuration list, the YAML editor and the service list with
  healthy instances. All requests of the pages go to the NAS address only (recorded with Playwright).
- gRPC port 19848 answers HTTP/2.
- Restart: stop about 2 s, healthy again after about 20 s, token, password and data kept.
- Own password written into the file: applied at the next start (about 40 s), the new password works, the old one is
  refused.
- Invalid file (a 5-character password): the container stops with "PlainKit: login/admin-password.txt needs a
  Password line (at least 10 characters)" and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new password is written and applied, the new password
  works, the old password and the old token are refused, configurations and persistent instances are kept.
- Container recreated with another IP (172.22.0.2 to 172.23.0.2): Raft elects its leader as `plainkit-nacos:7848`,
  services and configurations are kept.
- Logs: no password.
- Memory: about 1 GB.

## Results (aarch64, QEMU)

- Image nacos/nacos-server:v3.3.1-slim (linux/arm64), run under QEMU user emulation on x86_64.
- First start: the one-time set-up of the admin password took about 25 minutes under emulation, most of it the import
  of the AI skills and agent specs bundled in the image (366 entries, read from the image, no outbound connection).
- The first normal start after the set-up stopped with a Derby login timeout (XBDA0) under emulation, the restart
  policy started the container again, and the second start became healthy (console up after about 16 minutes).
- Sign-in with the password from the file works, admin initialisation is refused (409), requests without a token get
  401.
- A configuration was published and read back, a persistent instance was registered.
- `uname -m` in the container: aarch64.
- Memory: about 1.9 GB under emulation.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-configurations.png`: configurations of the group SHOP.
3. `03-edit-configuration.png`: a YAML configuration in the editor.
4. `04-services.png`: the service list with healthy instances.
