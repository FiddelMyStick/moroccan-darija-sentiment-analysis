# Portable CPU demo release

Version 0.2.0 added the fine-tuned MARBERT checkpoint as a tenth model. Version 0.2.1 added a Latin Darija and emoji smoke-test script. Version 0.3.0 improved the dashboard with selected-model percentages, per-comment labels, model comparisons and CSV export. Version 0.3.1 fixes the dashboard package import path in Docker. The trained models are unchanged.

The release uses one Docker image for the API and dashboard. The image includes the trained models and MARBERTv2 encoder. The target is Linux x86-64 with Docker Compose. No host Python, Conda or GPU is required.

Build the package on Legion with

```powershell
.\.venv\Scripts\python.exe -m darija_sentiment.bundle --release --version 0.3.1
```

Verify the ZIP against its accompanying `.zip.sha256` file and extract `release/darija-release-0.3.1.zip` into a new folder on Ubuntu. From that folder run

```bash
docker compose build api
API_PORT=8004 DASHBOARD_PORT=8504 docker compose up --no-build -d
docker compose ps
docker compose logs --tail=40 api dashboard
```

The default ports are 8000 and 8501. The example uses 8004 and 8504 to keep the previous demo running. Text predictions work without a YouTube key. Live video fetching needs `YOUTUBE_API_KEY` in the Compose environment.

This release is for local demonstration and validation. The API has no application-level authentication. Ubuntu validation of `0.2.0` passed for image build, API health, ten-model prediction and dashboard health.

For the illustrative script check, run `docker compose run --rm --no-deps api python -m darija_sentiment.research.variation_check --output /tmp/variation_smoke.json`. It runs the fine-tuned model on eight hand-written pairs. The output is not a real-world accuracy estimate.
