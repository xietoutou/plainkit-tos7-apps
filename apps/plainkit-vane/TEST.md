# Vane 1.12.2 for TOS 7: test report

Package: `plainkit-vane` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `itzcrazykns1337/vane:slim-v1.12.2` (the upstream project's official image, slim variant without the bundled
  search engine, unmodified);
- `searxng/searxng:2026.12.6-410179429` (the official SearXNG image);
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Upstream's default image runs SearXNG and Vane together and starts SearXNG with `sudo`, so it cannot run as a
  normal user. The package uses upstream's slim image and the official SearXNG image as two containers, the setup
  upstream documents for "your own SearXNG instance" (`SEARXNG_API_URL`).
- `plainkit-vane-init` (alpine, read-only root, all capabilities dropped) writes `searxng/settings.yml` (mode
  600) on first start: upstream defaults plus JSON output (Vane needs it), a random `secret_key`, the limiter
  and image proxy off (SearXNG is only reachable from Vane on the app's own network), and Wolfram Alpha on, as
  upstream's own SearXNG settings do. Engines that cannot work in this setup are set `inactive`: Wikipedia,
  Wikidata and OpenStreetMap require an operator contact URL, and Ahmia/Torch need Tor. Users can edit the file.
- `plainkit-vane-searxng` runs as `user: 1000:1000`. Its port is not published. The image's entrypoint prints
  a warning that its folders are not owned by its own `searxng` user; this is expected and harmless.
- `plainkit-vane` runs as `user: 1000:1000` and publishes port 3000 as 18100. `HOSTNAME=0.0.0.0` makes the
  Next.js server listen on all addresses (by default it binds to the container's host name only).
- The built-in "Transformers" embedding models are downloaded at first use into
  `node_modules/@huggingface/transformers/.cache`, which belongs to root in the image. Without a writable
  folder, uploading a file failed with `EACCES` in testing, so that path is mounted from `models`.
- Healthchecks: Vane `GET /` with the image's Node.js; SearXNG `GET /healthz` with `wget`; init: settings file present.

## How the AI part was tested

Vane needs an AI provider. For the test, a test-only LocalAI container (`localai/localai:v5.2.0`, not part of
the package) was attached to the app's network with the models `qwen3-1.7b` (chat) and `nomic-embed-text-v1.5`.
It was added in Vane's setup screen as an OpenAI connection with the base URL `http://vane-test-llm:8080/v1`,
the same way a user adds OpenAI or a local LocalAI/Ollama server. Answers from a 1.7B model on a CPU are slow
(1–10 minutes) and sometimes weak; with a cloud provider they take seconds.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for Vane, SearXNG and the init container |
| Start-up | all three containers healthy in about 35 seconds |
| Setup screen | connection types offered: OpenAI, Ollama, Gemini, Transformers, Groq, Lemonade, Anthropic, LM Studio. Added the test connection with one chat and one embedding model (screenshot 01), picked the models (screenshot 02) and finished; the home page shows weather and a news card (screenshot 03) |
| Private search engine | a JSON search from the Vane container to SearXNG returned 24 results; `/api/discover` returned 104 news items |
| Web question | "Search the web: when did Bangkok become the capital of Thailand?" was answered, with images and videos found through SearXNG beside the answer (screenshot 04). The small test model wrote the text itself and did not cite web pages in this run; the cited-source path is shown by the document question below |
| Document question | uploaded `family-notes.txt` and asked for the guest Wi-Fi password: the answer gives the right password and cites the uploaded file (screenshot 05). The default Transformers embedding model was downloaded into `models` (87 MB) |
| Discover and Library | news feed (screenshot 06); both chats listed in the Library (screenshot 07) |
| Uninstall + reinstall (data kept) | the setup screen does not come back, the connection and all three chats are still there, and the old answer opens (screenshot 08) |

## Notes for users and reviewers

- The description (`important`) explains:
  - the first-run setup (provider, API key or local server address, models) and where to change it later;
  - that Vane has no sign-in, so everyone who can open the page shares the connection and sees all chats, and
    that it should stay on the home network;
  - what is sent where: questions and found pages go to the chosen AI provider, searches go to public search
    engines through SearXNG;
  - that the built-in embedding models are downloaded on first file upload.
- Data: `DockerAppData/plainkit-vane` (`data`, `models`, `searxng`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
