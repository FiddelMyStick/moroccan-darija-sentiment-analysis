# Moroccan Darija YouTube sentiment analysis

Version 1.0.0 provides a FastAPI prediction service and a Streamlit dashboard for Moroccan Darija YouTube comments. Users can analyze a video or enter comments directly, view sentiment percentages and individual predictions, and export CSV results. Optional LLM themes cite selected comments.

## Project layout

| Location | Purpose |
|---|---|
| `darija_sentiment/` | Serving, prediction, shared text processing and model representations |
| `darija_sentiment/data_tools/` | Dataset preparation, collection and import |
| `darija_sentiment/training/` | Training, evaluation, comparison and experiment tracking |
| `darija_sentiment/research/` | Experimental Latin Darija checks |
| `dashboard/` | Streamlit interface |
| `experiments/` | Latency, drift, explanation and RAG demonstrations |
| `tests/` | Automated checks |
| `reports/` | Evaluation and course evidence |
| `docs/` | Release instructions, decisions and work history |
| `deployment/` | Portable demo environment template |

## Run locally

Use Python 3.11 and install the dependencies in `requirements.txt` and `requirements-dev.txt`. Install CPU PyTorch 2.7.1 from the PyTorch CPU package index for MARBERT inference. Model files are local assets and are distributed separately from the source.

```powershell
.\.venv\Scripts\python.exe -m uvicorn darija_sentiment.api:app --port 8000
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Run training and comparison from the project root after placing the datasets and model assets in their expected locations.

```powershell
.\.venv\Scripts\python.exe -m darija_sentiment.data_tools.dataset
.\.venv\Scripts\python.exe -m darija_sentiment.training.train_models --representation all --download-encoder
.\.venv\Scripts\python.exe -m darija_sentiment.training.compare
.\.venv\Scripts\python.exe -m darija_sentiment.training.track_runs
```

## Release and evidence

See [RELEASE.md](RELEASE.md) for the portable image, [USER_GUIDE.md](USER_GUIDE.md) for the dashboard, and [the service contract](docs/service-contract.md) for API clients.

The 1.0.0 tag passed Project tests and the image build. The user confirmed functional acceptance of the 1.0.0 deployment on the Ubuntu VM. See [the work log](docs/work-log.md), [acceptance notes](reports/final_acceptance.md) and [report support](reports/report_support.md) for evidence and limitations.

See [the 1.0.0 migration guide](docs/migration-1.0.0.md) for changed offline command paths.

For the report and presentation, start with [the colleague handoff](docs/report-handoff.md).

The code is MIT licensed. External datasets and pretrained weights retain their own terms.
