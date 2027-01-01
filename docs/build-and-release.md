# Building and releasing the demo

## Build types

The regular CI job tests the source and builds a development image. That image does not contain trained weights. The existing portable 0.3.1 ZIP contains the ten-model demo and can be built on the Ubuntu VM.

The optional 0.4.0 best-model build uses only the fine-tuned MARBERT checkpoint. Its image contains the application, tokenizer, checkpoint and metrics. It supports prediction and CSV export with one model. Multi-model comparison requires the full demo.

The 0.5.0 candidate uses the same verified fine-tuned checkpoint bundle and adds the optional RAG code. Theme generation stays opt-in and needs an LLM endpoint reachable from the API container. Its grounding and coverage limits mean this feature remains experimental. The 0.5.1 candidate contains the reviewed conservative prompt update and the same model bundle; it does not improve the sentiment classifier. The 0.5.2 candidate adds optional bearer-token protection, per-request YouTube-key override and a bounded configurable LLM timeout; it does not change model weights.

## Prepare the checkpoint bundle

On the machine with the trained checkpoint, from the project root

```powershell
.\.venv\Scripts\python.exe -m darija_sentiment.model_bundle pack --output release/best-model-0.4.0.zip
```

This creates a ZIP and a matching `.zip.sha256` file. The ZIP is a model asset and stays outside Git. Confirm the upstream model's redistribution terms before publishing it.

## Build on GitHub

1. Open **Actions**, select **Build best-model demo image**, and run it on the feature branch.
2. Set the semantic version, defaulting to `0.5.0`, and enter the public model ZIP URL and its SHA-256 value. The existing verified 0.4.0 model bundle can be reused.
3. The workflow checks the version, builds and smoke-tests `darija-sentiment:<version>-best`, then exposes a temporary downloadable Actions artifact containing a `.tar.gz` image, `compose.best.yaml`, `QUICKSTART.md` and blank `env.example`. The artifact is temporary and is not a registry publication.

The manually triggered workflow does not publish an image to a container registry. The VM already has Docker and runs prior demo versions on ports 8002–8005 and 8502–8505. Start a new demo on unused ports, such as 8006 and 8506, after checking the live VM status. Keep the existing demos intact while validating.

For versions after 0.5.0, set `DEMO_IMAGE` explicitly when starting Compose: the artifact's committed `compose.best.yaml` default remains `darija-sentiment:0.5.0-best`. For example, use `DEMO_IMAGE=darija-sentiment:0.5.2-best` for the 0.5.2 artifact.

The workflow artifact includes `QUICKSTART.md` and a blank `env.example`, generated from `docs/demo-quickstart.md` and `deployment/env.example`. The real YouTube API key and bearer token are intentionally not included; copy `env.example` to a host-local `.env` and keep it private. Set `HOST_BIND_ADDRESS` to the VM Tailscale IP when the dashboard should only listen on the tailnet interface.

## Run the downloaded image

For the current 0.5.2 package, extract the downloaded workflow artifact on the VM, copy `env.example` to `.env`, and load the image

```bash
gzip -dc darija-sentiment-0.5.2-best.tar.gz | docker load
DEMO_IMAGE=darija-sentiment:0.5.2-best API_PORT=8007 DASHBOARD_PORT=8507 docker compose -f compose.best.yaml up -d --no-build
```

The API and dashboard default to ports 8000 and 8501. Video fetching also requires the deployment's YouTube key. The optional LLM summary needs `LLM_BASE_URL` and `LLM_MODEL` configured for the API service. The VM image has no LLM endpoint configured by default, so leave summary generation off there unless a separately validated endpoint is available.

## Version history

Version branches contain new work before it is merged into `main`. Historical `snapshot-v*` tags identify reconstructed, anonymized source snapshots from the saved release ZIPs. They omit weights and datasets and are not original Git commits or complete runnable images.

The final VM demonstration and remote access check are planned after the release and RAG checks. Keep that deployment validation separate from the build artifact.
