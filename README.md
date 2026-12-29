# Moroccan Darija YouTube sentiment analysis

The project code is available under the [MIT license](LICENSE). External datasets and pretrained model weights are distributed separately and retain their respective terms.

The application analyzes YouTube comments, compares sentiment classifiers and summarizes positive and negative predictions. It supports direct text input as well as a video URL or ID.

## Project map

| Location | Purpose |
|---|---|
| `darija_sentiment/` | Data preparation, shared normalization, training, prediction, API and monitoring modules |
| `data/annotations/` | Canonical labeled sources, four annotator files, MSAC in JSON and reserve candidates |
| `artifacts/models/` | Trained classifiers, vectorizers and evaluation metrics |
| `artifacts/encoders/` | Local Arabic transformer encoder |
| `reports/` | Dataset manifest, comparison results and migration record |
| `dashboard/` | Streamlit interface |
| `tests/` | Offline automated tests |
| `legacy/` | Original scripts and historical experiments |
| `deploy/` | Compose deployment definition |

Read [docs/project_history.md](docs/project_history.md) for the project milestones. Detailed local notes and source datasets are kept outside the repository.

For the dashboard workflow, see [USER_GUIDE.md](USER_GUIDE.md). The current verification evidence and remaining delivery work are in [reports/final_acceptance.md](reports/final_acceptance.md).

Report preparation and demonstration materials are in [reports/report_support.md](reports/report_support.md), [reports/demo_plan.md](reports/demo_plan.md) and [reports/course_delivery_checklist.md](reports/course_delivery_checklist.md).

See [build and release instructions](docs/build-and-release.md) for the best-model image workflow and [work log](docs/work-log.md) for version milestones.

The optional theme-summary feature is described in [the RAG dashboard guide](docs/rag-dashboard.md).

## Data and evaluation

The four named files in `data/annotations/` are the authoritative new annotations. The held-out annotator's labeled examples are held out for testing. The other annotations and original YouTube labels contribute to training and video-group validation. MSAC contributes to training, with a separate stratified holdout for comparison. Normalized duplicate texts and conflicting labels are excluded. Unlabeled examples are skipped.

The held-out annotator's test examples can share videos with training examples. Video-group validation is the better measure of generalization to unseen videos. The MSAC holdout is from the same corpus as some training examples.

## Local commands

The project-local `.venv` was created from Python 3.11. Run commands from the project root. For a fresh environment, install `requirements.txt`, `requirements-dev.txt` and CPU PyTorch 2.7.1 from the PyTorch CPU package index.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m darija_sentiment.dataset
.\.venv\Scripts\python.exe -m darija_sentiment.train_models --representation all --download-encoder
.\.venv\Scripts\python.exe -m darija_sentiment.compare
.\.venv\Scripts\python.exe -m darija_sentiment.track_runs
.\.venv\Scripts\python.exe -m darija_sentiment.drift --write-reference
.\.venv\Scripts\python.exe -m darija_sentiment.predict --text "هادشي زوين"
```

The YouTube key is read from `.env`. The Arabic encoder is saved locally after its first download. Training uses the same splits for TF-IDF, locally trained Word2Vec and frozen MARBERTv2 embeddings.

The fine-tuned MARBERT checkpoint is available locally. See [the comparison](reports/finetune_comparison.md). To include it in CLI predictions, add `--include-finetuned` to the prediction command. Release `0.2.0` includes it as the tenth model; `0.1.0` retains the original nine.

## Application

Run the API and dashboard in separate terminals

```powershell
.\.venv\Scripts\python.exe -m uvicorn darija_sentiment.api:app --port 8000
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

The API exposes `/health`, `/stats` and `/v1/predict`. Prediction summaries are written to `logs/predictions.jsonl`. Run `.\.venv\Scripts\python.exe -m darija_sentiment.drift` to compare recent summaries with the training reference. The drift thresholds are preliminary indicators.

For a container build use `docker compose up --build`. The Compose deployment definition in `deploy/` expects the application image, model artifacts and a local `.env` file. Container execution requires Docker and has not been verified on Legion. The current API has no application-level authentication and is intended for local testing.
