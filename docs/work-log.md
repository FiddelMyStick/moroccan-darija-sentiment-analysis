# Project work log

## Baseline through 0.3.1

- Prepared labeled datasets, removed duplicate and conflicting text, and trained nine baseline classifiers plus a fine-tuned MARBERT model.
- Added the API, dashboard, model comparisons, CSV export, monitoring and local MLflow tracking.
- Validated the portable demo on Ubuntu. The corrected release includes the dashboard import path.
- Published the source baseline and fixed clean-checkout pytest imports. The GitHub test and development-image jobs passed.

## 0.4.0 preparation

- Replaced annotator names in current source and local annotation filenames with stable IDs. Verified unchanged split hashes.
- Prepared a best-model bundle and an opt-in GitHub Actions build that produces a downloadable Docker image artifact.
- Historical source snapshots are reconstructed from saved ZIPs with anonymized identifiers. They exclude model weights and data.
- The local LLM server reported the `local-model` alias. Live RAG generation and dashboard integration remain pending.

## Next

- Publish the best-model bundle after checking its redistribution terms, then run the image build workflow.
- Test evidence-linked RAG summaries and integrate them on a separate version branch.
- Finish the Ubuntu demo and remote-access validation after the image and RAG checks.

## 0.5.0 feature branch

- Added an opt-in dashboard theme summary using retrieved comments and the configured chat model.
- Added API fallback behavior and tests for generated evidence references. Live Qwen generation remains pending.
- Verified the published checkpoint checksum and observed Qwen return the expected JSON structure in a two-comment test. The theme labels were generic, so the prompt now requests specific topics and validation rejects bare sentiment labels. A live end-to-end summary remains to be checked.

### Live RAG check and follow-up

- The user verified the 0.4.0 best-model image on Ubuntu. API health and dashboard predictions worked.
- Qwen returned supported themes for four synthetic comments. On a real 20-row prediction export, the eight retrieved examples produced valid citations but some themes grouped unrelated comments or relied on questionable predicted labels.
- Updated `darija_sentiment/rag.py` to treat predicted labels as fallible, skip unclear or conflicting comments and group only directly supported topics. Added offline prompt and omission tests in `tests/test_rag_summary.py`.
- Legion checks passed with 40 pytest tests and Ruff. The updated prompt has not yet been tested against the live Qwen server. Citation validation checks IDs, not semantic truth.
- Added `docs/next-session-handoff.md` for the next session. Continue on the feature branch, validate the live prompt and integrated dashboard, then prepare the 0.5.0 release.

### Supervisor delivery update

- The user reran the updated prompt on the real export. Qwen generated Chinese themes and still grouped unrelated evidence. The prompt did not specify an output language. Semantic grounding remains unverified.
- Checked the current normalizer and legacy collector. The current flow does not filter French or English. The legacy collector used language detection to exclude those languages.
- Added `docs/supervisor-delivery-plan.md` with the supervisor's requirements, evidence, gaps and a two-day plan. Updated the handoff, delivery checklist and report support.
- The current dashboard already uses the FastAPI backend, which fetches YouTube comments. The working VM demo remains the presentation fallback. No new public deployment or live dashboard RAG validation was performed.

### Development and evidence

- Added English/French theme language selection to the optional RAG API, dashboard and CLI. Language compliance remains model-dependent.
- Added `experiments/benchmark_prediction.py` and ran the fine-tuned model on Legion CPU with four threads, one warmup and five repeats. Mean inference times were 39.3 ms for one, 104.0 ms for eight and 305.6 ms for 32 comments. Results are in `reports/prediction_latency.json`. These exclude startup and external services.
- Added `experiments/monitoring_demo.py` and recorded synthetic reference-like and shifted cases in `reports/drift_demo.json`. The shifted case triggered all three flags.
- Added `experiments/explain_tfidf.py` for logistic baseline feature contributions. A local run predicted negative for the illustrative phrase “هاد الشرح زوين بزاف”. This is a baseline diagnostic, not an explanation of the fine-tuned model.
- Added `docs/service-contract.md` for API clients. Updated the handoff to reflect the user's stateless-service preference and the development deadline.
- All 44 tests and Ruff passed on Legion. Changes remain local pending review and release validation. The security layer and final remote deployment remain unverified.
