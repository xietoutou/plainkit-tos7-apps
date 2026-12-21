# wikmd 1.10.7 for TOS 7: test report

Package: `plainkit-wikmd` (x86_64 only: the project publishes its image for amd64 only). Image, used unmodified and
pulled from Docker Hub: `linbreux/wikmd:v1.10.7` (the project's own image, wikmd: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. wikmd was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All pages and
the picture in the tests and screenshots were made up for this test (the picture is a drawing made for it).

## Packaging notes

- One container, `1000:1000` (upstream's image would run as root), all capabilities dropped, `no-new-privileges`,
  read-only root file system, `/tmp` as tmpfs.
- Editing is password protected with wikmd's own option (`PROTECT_EDIT_BY_PASSWORD`, `PASSWORD_IN_SHA_256`): adding,
  editing, moving and deleting pages and uploading or deleting pictures need the password. Reading needs none, as
  upstream (the description says so). The login file `login/edit-password.txt` (644) gets a random password at the
  first start and is read at every start. wikmd keeps sessions in memory, so a restart signs everyone out.
- Upstream's default `secret_key` is the same in every install. Here `SECRET_KEY` is random at every start (wikmd's
  Flask session only holds the theme and sorting choices, edit sessions use wikmd's own random token).
- Upstream starts Flask with `debug=True` (Werkzeug debugger). Flask's `run()` is wrapped so that debug is off,
  without changing upstream's files, and SIGTERM ends the server (Python as process 1 ignores it otherwise).
- Local mode (upstream option): wikmd serves its web libraries (Bootstrap, jQuery, CodeMirror, Mermaid, FilePond and
  others) itself instead of loading them from CDNs in the browser. The helper downloads them once at the first start
  from the CDN addresses in upstream's list into `webdeps/` and copies them in at each start.
- Upstream's code is copied to `/tmp` at each start (local mode writes the libraries next to it). In that copy:
  - the plugin list leaves out `plantuml` (it sends diagrams to plantuml.com). Upstream's `WIKI_PLUGINS` variable is
    read as single letters, so the list is set in the copy of `wikmd-config.yaml`;
  - the sample pages wikmd copies into an empty wiki load pictures from i.ibb.co, upload.wikimedia.org and
    via.placeholder.com, and the swagger example loads petstore3.swagger.io. These are replaced by pictures that
    come with wikmd and a placeholder, so the pages load nothing from other hosts.
- git commits are made as `wikmd <wikmd@localhost>` (upstream's settings did not reach git: the first commit failed
  without them). Syncing with a remote repository stays off.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: libraries downloaded, sample pages copied, git repository created with the first commit, answering about 10 s after creation. uid 1000, CapEff 0, NoNewPrivs 1 in all processes. Writing outside the data folders fails (read-only root). "Debug mode: off" | PASS |
| Reading without a password: home page, sample pages, list, search, knowledge graph. The browser contacts only the app's host (signed out and signed in) | PASS |
| Edit password (asked on New): three new pages, one in a subfolder, with a table, a Mermaid diagram (drawn), a note and a link. Edit of a page kept. Search finds the new pages. A picture uploaded in the editor is saved in `img/`, wikmd shows the line to paste, the picture shows in the page. A page deleted. Every change is a git commit | PASS |
| Without the password: Delete, Edit and New open the password form, POST to edit, add_new and the picture upload are refused, a made-up session cookie is refused, nothing changes on disk. A wrong password is refused | PASS |
| Password changed in the file, restart: the new one works, the old one is refused. Password too short: the message, the app does not start until the file is fixed. File deleted: a new one with a new random password is written and works | PASS |
| Libraries: on later starts nothing is downloaded (reused from `webdeps/`) | PASS |
| No edit password in the logs | PASS |
| `docker restart`: answering after 1.7 s, pages and history there. `docker kill` then start: answering after 1.5 s. `docker stop` 0.6 s, exit 0. Compose down and up: answering after 1.3 s | PASS |
| Connections: during a 150 s watch, none apart from the incoming browser connections | PASS |
| Memory: about 71 MB. Image: about 163 MB download, 471 MB unpacked | PASS |

## Screenshots

`screenshots/`: 01 a page with a picture and a table, 02 a page with a Mermaid diagram, 03 the list of all pages,
04 search results, 05 the knowledge graph, 06 the editor, 07 a new page.
