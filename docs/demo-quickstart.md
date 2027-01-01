# Moroccan Darija sentiment demo 0.5.2

This portable package contains the prebuilt Docker image, Compose file, and this guide. The source code remains in the GitHub repository. Do not put API keys in the image or share them in chat.

## 1. Load and start

Extract this ZIP into a new directory on the Ubuntu Docker machine. In that directory, load the image:

```bash
gzip -dc darija-sentiment-0.5.2-best.tar.gz | docker load
```

Create a private local environment file from the included template:

```bash
cp env.example .env
chmod 600 .env
nano .env
```

Set `YOUTUBE_API_KEY` to your own YouTube Data API v3 key. Leave the LLM settings blank until you have an endpoint reachable from the API container. Save and close the editor. The key is not included in this package.

Set a private shared API token if the API should require authentication. Generate it on the VM with `openssl rand -hex 32`, then put the same value in `API_BEARER_TOKEN` here. Keep the `.env` file private. Leave it blank only when access is restricted to a trusted network. `LLM_TIMEOUT_SECONDS` defaults to 45 seconds and accepts values from 1 to 300. Compose binds ports to `HOST_BIND_ADDRESS`; its default is `0.0.0.0` for general Docker hosts. Set it to the VM's Tailscale IP to listen only on that interface.

Start the demo alongside older versions using the versioned image name and unused ports:

```bash
DEMO_IMAGE=darija-sentiment:0.5.2-best API_PORT=8007 DASHBOARD_PORT=8507 docker compose -f compose.best.yaml up -d --no-build
docker compose -f compose.best.yaml ps
curl --retry 30 --retry-connrefused --retry-delay 2 -fsS http://localhost:8007/health
```

Open `http://<VM-address>:8507/` in a browser. For the current VM over Tailscale, use `http://100.66.147.42:8507/`. Set `HOST_BIND_ADDRESS=100.66.147.42` in `.env` before starting to bind only to that interface. If using a generic VM without Tailscale, retain `HOST_BIND_ADDRESS=0.0.0.0` and protect the service at its network boundary.

If you change `.env` after starting the API, recreate the API container so Compose passes the updated values:

```bash
DEMO_IMAGE=darija-sentiment:0.5.2-best API_PORT=8007 DASHBOARD_PORT=8507 docker compose -f compose.best.yaml up -d --no-build --force-recreate api dashboard
```

## 2. Use the demo

- **YouTube video:** paste a public video URL or ID, set a comment limit, and analyze. The server uses its `.env` key by default. The optional password field sends a caller's key for that request only, so changing keys does not require restarting the API. The dashboard process does not save it to logs; use HTTPS or a trusted private network.
- **Comments:** paste one comment per line. The current text box treats each line as a separate comment, so embedded line breaks in a comment become multiple inputs. The API JSON endpoint preserves multiline strings.
- The dashboard shows per-comment sentiment predictions, aggregate sentiment percentages, model consensus, and CSV export.
- Sentiment percentages come from the trained classifier. They are not accuracy scores.

The API is available on port 8007. `GET /health` checks model startup. `POST /v1/predict` accepts either comments or a YouTube URL. When `API_BEARER_TOKEN` is configured, include its bearer token. For one-off caller-owned YouTube credentials, add `X-YouTube-API-Key`; this overrides the server key only for that request. The dashboard has a password field for the same override:

```json
{"comments":["هادشي زوين بزاف","هادشي خايب بزاف"]}
```

```json
{"video":"https://www.youtube.com/watch?v=VIDEO_ID","limit":10}
```

```bash
curl -H "Authorization: Bearer $API_BEARER_TOKEN" \
  -H "X-YouTube-API-Key: $CALLER_YOUTUBE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"video":"https://www.youtube.com/watch?v=VIDEO_ID","limit":10}' \
  http://<VM-address>:8007/v1/predict
```

## 3. Optional LLM theme summary

The checkbox enables theme generation from selected comments. It is an experimental feature: summaries can omit comments, and valid evidence IDs do not guarantee that a theme is correct. Current theme output choices are English and French; input comments can be Moroccan Darija in Arabic or Latin script.

The image does not include an LLM or model weights for Qwen. To use this feature, set both variables in `.env`:

```dotenv
LLM_BASE_URL=http://REACHABLE-LLM-HOST:8080
LLM_MODEL=local-model
```

The URL must be reachable from inside the API container. `127.0.0.1` means the API container itself, not Elucidator or the Ubuntu VM host. Do not expose an unauthenticated LLM server to the public internet. After changing these settings, recreate the API container using the command above. If the endpoint is blank/unreachable, sentiment predictions continue but no generated themes are returned.

## 4. Stop this demo

From this directory:

```bash
DEMO_IMAGE=darija-sentiment:0.5.2-best API_PORT=8007 DASHBOARD_PORT=8507 docker compose -f compose.best.yaml down
```

This stops only the 0.5.2 Compose project. It does not remove image data or affect other demo versions.
