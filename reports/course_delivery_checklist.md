# Course delivery checklist

| Area | Status | Evidence |
|---|---|---|
| File-based data preparation | Complete | `darija_sentiment/dataset.py`, `reports/dataset_manifest.json` |
| Model training and comparison | Complete | `darija_sentiment/train_models.py`, `reports/model_comparison.md` |
| Fine-tuning and evaluation | Complete | `reports/finetune_comparison.md`, `reports/validation_diagnostics.json` |
| Local experiment tracking | Implemented and run | `darija_sentiment/track_runs.py`, `mlflow.db`; fine-tuned metrics recorded |
| Automated tests and lint | Passed locally | 32 tests and Ruff passed on Legion |
| API and dashboard | Verified on Ubuntu | User reported live 0.3.1 video analysis and CSV export |
| Portable Docker package | Verified | 0.3.1 archive checks passed and user reported a working dashboard |
| Prediction monitoring | Implemented | Summary logs and `darija_sentiment/drift.py`; flags use consensus summaries |
| CI test and image build definitions | Present | `.github/workflows/ci.yml` now includes an image import smoke check; remote run unverified |
| Automated image publishing and deployment from a published image | Incomplete | Current validated workflow transfers a ZIP and builds on Ubuntu |
| Optional LLM and retrieval | Prototype | `experiments/rag_summary.py`; offline retrieval and mocked generation passed, live server untested |

For the course submission, distinguish the live Ubuntu demonstration from uncompleted automation. This workspace has no Git repository, so no branch or GitHub Actions run was created here. The course addendum contains additional engineering requirements that need supervisor review before claiming full compliance.
