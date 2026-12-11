# Hasura GraphQL Engine for TerraMaster TOS 7

Docker app package of [Hasura GraphQL Engine](https://github.com/hasura/graphql-engine) for the TOS 7 App Center.
Upstream project: https://github.com/hasura/graphql-engine (Apache-2.0 license). Images: `hasura/graphql-engine:v2.51.9-ce`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Hasura icon (assets/brand/hasura_icon_colour.svg), unchanged except for its width and height attributes.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Hasura GraphQL Engine, Apache-2.0 license, source code at https://github.com/hasura/graphql-engine.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18107` | Web UI access (container port mapped to host port 18107) |
| File System: `DockerAppData/plainkit-hasura/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-hasura/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database: your tables and Hasura metadata)`
- `secrets -> /secrets (database password, generated on first start)`
- `login -> /login (admin secret for the console and API, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-console-sign-in](screenshots/01-console-sign-in.png)
![02-graphiql](screenshots/02-graphiql.png)
![03-table-after-reinstall](screenshots/03-table-after-reinstall.png)
