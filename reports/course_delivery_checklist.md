# Course delivery checklist

| Area | Status | Evidence |
|---|---|---|
| File-based data preparation | Complete | `darija_sentiment/dataset.py`, `reports/dataset_manifest.json` |
| Model training and comparison | Complete | `darija_sentiment/train_models.py`, `reports/model_comparison.md` |
| Fine-tuning and evaluation | Complete | `reports/finetune_comparison.md`, `reports/validation_diagnostics.json` |
| Local experiment tracking | Implemented and run | `darija_sentiment/track_runs.py`, `mlflow.db`; fine-tuned metrics recorded |
| Automated tests and lint | Passed locally; CI pending for current changes | 47 tests and Ruff passed locally after adding optional API bearer auth, per-request YouTube keys and configurable LLM timeout. New workflow packaging changes need a GitHub Actions run. |
| API and dashboard | Verified on Ubuntu | User reported live 0.3.1 video analysis and CSV export, and 0.4.0 best-model health and dashboard predictions |
| Portable Docker package | Verified | User loaded the 0.4.0 best-model image built by GitHub Actions on Ubuntu |
| Prediction monitoring | Implemented | Summary logs and `darija_sentiment/drift.py`; flags use consensus summaries |
| CI test and image build definitions | Passed | Project tests run `52946110953` and image build/smoke test `52946146386` passed for version-aware commit `5818929` |
| Automated image publishing and deployment from a published image | Partially complete | The 0.5.0 candidate image built, smoke-tested and exported as a temporary Actions artifact, staged on Legion. VM loading and registry publishing remain pending. |
| Optional LLM and retrieval | Integrated, experimental | API and dashboard checks passed for off/on, English/French and unavailable-LLM fallback. User reports a later VM theme sample with plausible cited themes; one sample does not prove semantic accuracy. Qwen endpoint connectivity from VM was reported at 3 ms for model listing and 60 ms for a tiny completion. Version 0.5.1 is running on the VM; 0.5.2 is not yet built/deployed. |
| API access controls and request-level YouTube key | Implemented locally; release validation pending | `API_BEARER_TOKEN` protects `/v1/predict` and `/stats`; dashboard forwards it server-side. `X-YouTube-API-Key` overrides the server key for one request and is not included in prediction logs. No per-user quotas or identity. |
| Presentation and report | In progress | See `docs/supervisor-delivery-plan.md` for the 15-minute demo and 20–30 page report requirements. |

For the course submission, distinguish the live Ubuntu demonstration from uncompleted automation. Review the course addendum and supervisor delivery plan before claiming full compliance.
