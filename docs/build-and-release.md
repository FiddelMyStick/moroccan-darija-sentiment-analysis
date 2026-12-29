# Building and releasing the demo

## Build types

The regular CI job tests the source and builds a development image. That image does not contain trained weights. The existing portable 0.3.1 ZIP contains the ten-model demo and can be built on the Ubuntu VM.

The optional 0.4.0 best-model build uses only the fine-tuned MARBERT checkpoint. Its image contains the application, tokenizer, checkpoint and metrics. It supports prediction and CSV export with one model. Multi-model comparison requires the full demo.

## Prepare the checkpoint bundle

On the machine with the trained checkpoint, from the project root

```powershell
.\.venv\Scripts\python.exe -m darija_sentiment.model_bundle pack --output release/best-model-0.4.0.zip
```

This creates a ZIP and a matching `.zip.sha256` file. The ZIP is a model asset and stays outside Git. Confirm the upstream model's redistribution terms before publishing it.

## Build on GitHub

1. After the 0.4.0 branch is merged, attach the model ZIP to a GitHub Release. Keep its SHA-256 value from the companion file.
2. Open **Actions**, select **Build best-model demo image**, and run the workflow on the desired version.
3. Enter the public model ZIP URL and its SHA-256 value.
4. The workflow builds and smoke-tests the image, then exposes a temporary downloadable Actions artifact containing a `.tar.gz` image.

The workflow requires a model bundle URL. It has not been run against a published checkpoint yet. It does not publish an image to a container registry.

## Run the downloaded image

After downloading and extracting the Actions artifact, load the image on the Docker machine

```bash
gzip -dc darija-sentiment-0.4.0-best.tar.gz | docker load
docker compose -f compose.best.yaml up -d --no-build
```

The default API and dashboard ports are 8000 and 8501. Video fetching also requires the deployment's YouTube key. Use different ports when another demo is running.

## Version history

Version branches contain new work before it is merged into `main`. Historical `snapshot-v*` tags identify reconstructed, anonymized source snapshots from the saved release ZIPs. They omit weights and datasets and are not original Git commits or complete runnable images.

The final VM demonstration and remote access check are planned after the release and RAG checks. Keep that deployment validation separate from the build artifact.
