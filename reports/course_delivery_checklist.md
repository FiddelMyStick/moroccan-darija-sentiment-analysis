# Course delivery checklist

| Area | Status | Evidence |
|---|---|---|
| File-based data preparation | Complete | `darija_sentiment/data_tools/dataset.py`, `reports/dataset_manifest.json` |
| Model training and comparison | Complete | `darija_sentiment/training/train_models.py`, `reports/model_comparison.md` |
| Fine-tuning and evaluation | Complete | `reports/finetune_comparison.md`, `reports/validation_diagnostics.json` |
| Local experiment tracking | Implemented and run | `darija_sentiment/training/track_runs.py`, `mlflow.db`; fine-tuned metrics recorded |
| Automated tests and lint | Prior baseline passed; 1.0.0 CI pending | 47 tests and Ruff passed locally for the 0.5.2 implementation. Ruff and static module parsing passed for the 1.0.0 reorganization. Check the release branch CI result before acceptance. |
| API and dashboard | Verified on Ubuntu and over Tailscale | User verified 0.5.2 health, unauthenticated 401/authenticated 200, and dashboard RAG output. Legion reached 8007/8507 on VM Tailscale IP; dashboard port on VM LAN IP failed. |
| Portable Docker package | Verified through 0.5.2 | User loaded `darija-sentiment:0.5.2-best` on Ubuntu and `/health` returned `{"status":"ok","models_loaded":true}`. API/dashboard run at Tailscale-bound 8007/8507 alongside older demos. |
| Prediction monitoring | Implemented | Summary logs and `darija_sentiment/drift.py`; flags use consensus summaries |
| CI test and image build definitions | Passed | Project tests run `52946110953` and image build/smoke test `52946146386` passed for version-aware commit `5818929` |
| Automated image publishing and deployment from a published image | Partially complete | GitHub Actions builds and exports temporary downloadable image artifacts; the 0.5.2 artifact is running on the VM. Registry publishing and automated deployment remain incomplete. |
| Optional LLM and retrieval | Integrated and live-tested, experimental | User reports 0.5.2 dashboard theme output with citations. Small live examples do not establish semantic accuracy or broad coverage. Elucidator Qwen endpoint is reachable from the VM per the earlier 3 ms model-list/60 ms tiny-completion check. |
| API access controls and request-level YouTube key | Implemented and auth-smoke-tested | User confirmed `/v1/predict` returns 401 without a token and 200 with one. `API_BEARER_TOKEN` also protects `/stats`; dashboard forwards it server-side. `X-YouTube-API-Key` and dashboard password override are available. No per-user quotas or identity. The 0.5.2 dashboard/API ports are bound to the VM Tailscale IP; older demo versions remain bound to all interfaces. |
| Presentation and report | In progress | See `docs/supervisor-delivery-plan.md` for the 15-minute demo and 20–30 page report requirements. |

For the course submission, distinguish the live Ubuntu demonstration from uncompleted automation. Review the course addendum and supervisor delivery plan before claiming full compliance.
