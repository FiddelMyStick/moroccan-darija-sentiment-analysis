# Course delivery checklist

| Area | Status | Evidence |
|---|---|---|
| File-based data preparation | Complete | `darija_sentiment/data_tools/dataset.py`, `reports/dataset_manifest.json` |
| Model training and comparison | Complete | `darija_sentiment/training/train_models.py`, `reports/model_comparison.md` |
| Fine-tuning and evaluation | Complete | `reports/finetune_comparison.md`, `reports/validation_diagnostics.json` |
| Local experiment tracking | Implemented and run | `darija_sentiment/training/track_runs.py`, `mlflow.db`; fine-tuned metrics recorded |
| Automated tests and lint | Passed for 1.0.0 | Ruff and static module parsing passed locally. Project tests passed on the release branch and tag in runs `53225299806` and `53225666019`. |
| API and dashboard | 1.0.0 functionally accepted on Ubuntu | User confirmed the 1.0.0 dashboard and functional checks. Earlier 0.5.2 checks included access over Tailscale. |
| Portable Docker package | Verified through 1.0.0 on Archer | User loaded `darija-sentiment:1.0.0-best` and `/health` returned `{"status":"ok","models_loaded":true}`. See `reports/final_acceptance.md` for evidence scope. |
| Prediction monitoring | Implemented | Summary logs and `darija_sentiment/drift.py`; flags use consensus summaries |
| CI test and image build definitions | Passed | Tagged Project tests `53225666019` and best-model image build with prediction smoke check `53225665904` passed for `v1.0.0`. |
| Automated image publishing and deployment from a published image | Partially complete | GitHub Actions builds and exports temporary downloadable image artifacts; 1.0.0 was loaded manually on Archer. Registry publishing and automated deployment remain incomplete. |
| Optional LLM and retrieval | Integrated and live-tested, experimental | User reports 0.5.2 dashboard theme output with citations. Small live examples do not establish semantic accuracy or broad coverage. Elucidator Qwen endpoint is reachable from the VM per the earlier 3 ms model-list/60 ms tiny-completion check. |
| API access controls and request-level YouTube key | Implemented and auth-smoke-tested | User confirmed `/v1/predict` returns 401 without a token and 200 with one. `API_BEARER_TOKEN` also protects `/stats`; dashboard forwards it server-side. `X-YouTube-API-Key` and dashboard password override are available. No per-user quotas or identity. The 0.5.2 dashboard/API ports are bound to the VM Tailscale IP; older demo versions remain bound to all interfaces. |
| Presentation and report | In progress | See `docs/supervisor-delivery-plan.md` for the 15-minute demo and 20–30 page report requirements. |

For the course submission, distinguish the live Ubuntu demonstration from uncompleted automation. Review the course addendum and supervisor delivery plan before claiming full compliance.
