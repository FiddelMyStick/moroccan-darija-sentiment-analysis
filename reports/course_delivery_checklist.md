# Course delivery checklist

| Area | Status | Evidence |
|---|---|---|
| File-based data preparation | Complete | `darija_sentiment/dataset.py`, `reports/dataset_manifest.json` |
| Model training and comparison | Complete | `darija_sentiment/train_models.py`, `reports/model_comparison.md` |
| Fine-tuning and evaluation | Complete | `reports/finetune_comparison.md`, `reports/validation_diagnostics.json` |
| Local experiment tracking | Implemented and run | `darija_sentiment/track_runs.py`, `mlflow.db`; fine-tuned metrics recorded |
| Automated tests and lint | Passed locally | 44 tests and Ruff passed on Legion on the 0.5.0 feature branch |
| API and dashboard | Verified on Ubuntu | User reported live 0.3.1 video analysis and CSV export, and 0.4.0 best-model health and dashboard predictions |
| Portable Docker package | Verified | User loaded the 0.4.0 best-model image built by GitHub Actions on Ubuntu |
| Prediction monitoring | Implemented | Summary logs and `darija_sentiment/drift.py`; flags use consensus summaries |
| CI test and image build definitions | Passed | User reported GitHub Actions run 52938227917 passed for feature commit f35bef2 |
| Automated image publishing and deployment from a published image | Partially complete | The 0.4.0 workflow builds and exports a temporary Actions artifact. Registry publishing remains incomplete. |
| Optional LLM and retrieval | Experimental | Latest live English output still mischaracterized C007 and C005. Dashboard integration needs live validation. |
| Presentation and report | In progress | See `docs/supervisor-delivery-plan.md` for the 15-minute demo and 20–30 page report requirements. |

For the course submission, distinguish the live Ubuntu demonstration from uncompleted automation. Review the course addendum and supervisor delivery plan before claiming full compliance.
