# Build and release

## Build the 1.0.0 artifact

Pushing the `v1.0.0` tag starts **Build best-model demo image** with the checkpoint below. The workflow can also be run manually from GitHub Actions on `release/1.0.0` with version `1.0.0` and the same checkpoint values.

Use the existing verified checkpoint bundle when appropriate.

- Model URL `https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/releases/download/model-0.4.0/best-model-0.4.0.zip`
- SHA-256 `7e641a85c3adba8f48204cfb2b6ada8478e0e5c214e9485e9b9518996c17c798`

The workflow downloads the checkpoint, builds the image, runs a prediction smoke check and exports a temporary Actions artifact. Download `darija-sentiment-1.0.0-best` after the run succeeds. It contains the image archive, `compose.best.yaml`, `QUICKSTART.md` and `env.example`.

The [1.0.0 build](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225665904) passed in 3m31s. GitHub reports artifact digest `sha256:70b677e96c4323453359819d8b5c401e5af1501fa9e36e7125f2891cfcaec491`. The [tagged Project tests](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225666019) passed in 2m48s.

The artifact is temporary. A registry publication and automatic deployment are outside the current release workflow.

## Run the artifact

Follow [the quick start](demo-quickstart.md). Use separate ports when an earlier version is running. The image contains the fine-tuned model only. The full comparison image uses a separate Dockerfile and requires the additional model assets.

## Prepare a checkpoint bundle

From a machine with the trained checkpoint, run

```powershell
.\.venv\Scripts\python.exe -m darija_sentiment.model_bundle pack --output release/best-model-0.4.0.zip
```

The command creates a ZIP and a checksum file. Model assets and local datasets remain outside Git. Earlier release results and decisions are recorded in [the work log](work-log.md).
