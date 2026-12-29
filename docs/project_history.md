# Project milestones

## Baseline

- Consolidated labeled sources and added reproducible, deduplicated evaluation splits.
- Trained TF-IDF, Word2Vec and frozen MARBERT classifiers, then fine-tuned MARBERT and compared held-out results.
- Added a FastAPI service and Streamlit dashboard for YouTube and direct-text analysis, model voting and CSV export.
- Added local MLflow tracking, automated tests, summary logging and drift checks.
- Validated the portable CPU demo on an Ubuntu Docker VM. The corrected 0.3.1 release includes the dashboard import-path fix.

## Experimental work

- Evaluated a limited Latin Darija word mapper on illustrative examples. It remains outside production inference.
- Added an isolated retrieval and LLM summary prototype. Live model generation and dashboard integration remain to be validated.

## Repository scope

Source, tests and aggregate reports are versioned. Raw datasets, local environment files, trained weights, logs and release archives are kept separately. Reproducing full training or inference requires those local assets.
