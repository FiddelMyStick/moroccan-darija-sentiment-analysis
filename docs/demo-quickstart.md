# Moroccan Darija sentiment demo 1.0.0

The portable artifact contains a prebuilt CPU image, Compose file and environment template. The image includes the fine-tuned MARBERT checkpoint. The optional LLM runs separately.

## Hosted and standalone use

For hosted use, the operator runs the image once on Archer. Visitors use the dashboard or the API at the operator-provided address and do not need Docker, Python, MARBERT or Qwen installed. The optional LLM runs on a separate machine and is only needed for theme generation.

For standalone use, another operator runs the same image on a Docker host. Direct text predictions work with the bundled model. Video retrieval needs a YouTube Data API key configured on the server or supplied for that request. The optional theme summary needs a reachable LLM endpoint. Neither external service is bundled in the image.

The dashboard and external clients both use the same FastAPI prediction service. See `docs/service-contract.md` in the source repository for the full request and response contract. The running API also exposes `/docs`.

## Load and start

Extract the downloaded artifact into a new directory on the Docker host. From that directory run

```bash
gzip -dc darija-sentiment-1.0.0-best.tar.gz | docker load
cp env.example .env
chmod 600 .env
nano .env
```

Set the deployment's YouTube key and any existing API and LLM settings in the private environment file. The LLM endpoint must be reachable from the API container. Choose unused host ports. The example uses 8008 for the API and 8508 for the dashboard.

```bash
docker compose -f compose.best.yaml up -d --no-build
docker compose -f compose.best.yaml ps
curl --retry 30 --retry-connrefused --retry-delay 2 -fsS http://localhost:8008/health
```

Open the dashboard on port 8508 at the address used by your deployment. If the host binding differs from localhost, use that address for the health check too.

## Use the demo

Enter a YouTube URL or ID and choose a comment limit. Direct text input accepts one comment per line. The dashboard displays predictions, percentages, consensus and CSV export. Optional themes include evidence IDs for review.

API clients can send JSON to `POST /v1/predict`. See the service contract for request fields, responses and access requirements.

## Stop

```bash
docker compose -f compose.best.yaml down
```

This stops the Compose project and retains the image.
