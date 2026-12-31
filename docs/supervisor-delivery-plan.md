# Supervisor requirements and two-day delivery plan

## Decision

Present one application with a reusable FastAPI backend and a Streamlit dashboard that calls that same backend. YouTube fetching belongs in the backend. External users can call the prediction contract or try the dashboard. This already largely matches the current implementation. Keep training and MLflow separate from the serving containers. Avoid splitting into additional services just for the presentation.

The user clarified that “sessions” means accounts and authentication. They do not want account management for this stateless service. The user has two days for development, and colleagues will prepare the report and presentation. Prioritize useful application improvements and reproducible evidence for those colleagues. A public hosted service is a separate delivery decision. The validated VM demo does not establish public-service readiness.

## Requirements and evidence

| Supervisor question | Current evidence and remaining work |
|---|---|
| Purpose, audience, domain | Moroccan video creators and analysts can inspect sentiment in available top-level comments. Explain sampling bias and the limits of binary labels. |
| Expected metric and threshold | Use video-group validation macro F1 for model selection. Fine-tuned MARBERT scored 0.7428 versus frozen MARBERT + logistic 0.7298 in one run. No supervisor target was recorded. State that explicitly and ask what threshold is required. |
| Baselines and evaluation | `reports/model_comparison.md` lists baseline classifiers. `reports/finetune_comparison.md` includes holdouts and caveats. Annotator holdout F1 was 0.6797 for fine-tuned MARBERT. Do not interpret live prediction percentages as accuracy. |
| Data and preprocessing | `darija_sentiment/dataset.py`, `darija_sentiment/text.py`, and `reports/dataset_manifest.json` describe split preparation and normalization. Explain deduplication, conflicting labels, video grouping and limited Latin Darija support. |
| Architecture, interface and endpoints | `reports/report_support.md`, `dashboard/app.py` and `darija_sentiment/api.py` show Streamlit → FastAPI → YouTube / preprocessing / models. Document GET /health, GET /stats and POST /v1/predict with example inputs and outputs. |
| MLflow | `darija_sentiment/track_runs.py` records experiments in local SQLite `mlflow.db`. MLflow is not a required serving container. Show recorded runs on Legion if available. |
| RAG usefulness | Optional retrieval selects representative predicted comments for cited themes. It does not determine sentiment percentages. Integrated API/dashboard checks succeeded with Qwen2.5-7B in English and French, including an unavailable-LLM fallback. Theme coverage was 5/8 and 4/8 retrieved IDs in API runs; C007, C010 and Latin-Darija C008 were omitted. Keep experimental and disclose that this small sample does not establish semantic accuracy. |
| Explainability | Show per-comment predictions, model agreement and disagreements. These are diagnostic signals, not causal explanations of a transformer decision. Distinguish retrieved citations from explanations of the classifier. |
| Cost and impact | Explain the consequences of false positives and false negatives in this use case. For the supervisor's meal example, overprediction can waste ingredients and labor, while underprediction can cause shortages and lost sales. Relative cost depends on unit costs and unmet demand. No measured monetary cost is available. |
| Drift and monitoring | `darija_sentiment/drift.py` compares mean length, Arabic-script fraction and predicted positive rate with training references. Show the recorded four-comment drift example as a noisy smoke test. Add a reproducible synthetic drift demonstration and explain thresholds and sample-size limitations. |
| Latency | Model-only and FastAPI TestClient timings are now in `reports/prediction_latency.json` and `reports/api_latency.json`. The latest API means are 222.8 ms for 1 comment, 337.9 ms for 8 and 762.2 ms for 32, on Legion CPU with four Torch threads and five repeats. These exclude process startup, socket network, YouTube and LLM. |
| Direct and indirect ingestion concerns | Supervisor requests a security discussion. A dedicated security assessment remains outstanding; no assessment is established by the existing functional tests. Arrange appropriate review with the supervisor or qualified reviewer. |
| Delivery and bibliography | GitHub Actions builds and tests source, and a manually triggered workflow exports a temporary image artifact. Registry publishing remains incomplete. Prepare the report, references, image instructions and reproducible demo. |

## Latest real RAG check

The updated prompt was evaluated with the same eight retrieved IDs using Qwen2.5-7B Q4. In English and French, the API returned valid evidence IDs and themes judged supported on this sample. It omitted C007 and C010, which were predicted Positive despite complaint-like text, and C008 in Latin Darija. Coverage was 5/8 IDs for English and 4/8 for French. C005's French theme simplified a broader historical/identity argument. Two earlier prompt runs failed evidence validation, and outputs can vary. Integrated dashboard checks confirmed the optional summary section, language selector and graceful fallback when the LLM is unavailable. The text-entry mode splits one comment per line; embedded newlines in a pasted comment changed a 10-comment test into 14 inputs, so dashboard and API coverage results from that run are not directly comparable. This feature is integrated but remains experimental; it does not calculate sentiment percentages. The current theme outputs are English/French, while input comments may be Arabic-script Darija or Latin Darija. Do not infer that output-language selection filters input languages.

## Priorities before presentation

1. Freeze the working 0.4.0 VM demo as fallback. Confirm live YouTube analysis and CSV export on the chosen video. Keep a saved result for interruptions.
2. Keep the optional RAG UI in the final app as an incomplete/experimental feature. API and dashboard integration has been checked against a reachable LLM, including disabled and unavailable-LLM paths. Review the current uncommitted prompt patch, then build a new versioned image because the existing 0.5.0 artifact predates it. Keep 0.4.0 available as the VM fallback and do not claim general semantic accuracy.
3. Update the architecture and API contract in the report. Show dashboard and API as two entry points to the same backend. Document one direct-text and one video request, error cases and response fields from the actual API.
4. Produce a measured drift example and end-to-end latency figures. Separate model latency, YouTube wait time and optional LLM time. Record the exact procedure and results.
5. Prepare the 20–30 page report with bibliography, diagrams, data provenance, preprocessing examples, evaluation methodology, baseline comparisons, costs, limitations and delivery evidence. Use actual references for datasets, models, tools and methods. Verify course expectations with the supervisor.
6. Rehearse a 15-minute presentation and demo. Suggested timing is 3 minutes for problem and users, 4 for data and evaluation, 3 for architecture and operations, 4 for demo and 1 for limitations and next steps.
7. Record verified outcomes in `docs/work-log.md`, update `reports/course_delivery_checklist.md` and `reports/report_support.md`, and preserve the stable branch. Resolve any explicit submission requirements before pursuing public hosting or extra microservices.

## Development update

- The optional theme request now selects English or French explicitly through the API, dashboard and CLI. LLM compliance and semantic grounding remain unverified on a new live run.
- `experiments/benchmark_prediction.py` measures local fine-tuned inference. The Legion CPU run used four Torch threads, one warmup and five repeats. Mean times were 39.3 ms for one comment, 104.0 ms for eight and 305.6 ms for 32. These exclude startup, HTTP, YouTube and LLM time. See `reports/prediction_latency.json`.
- `experiments/monitoring_demo.py` exercises the existing drift rules with synthetic reference-like and shifted summaries. The first did not flag drift and the second flagged all three signals. See `reports/drift_demo.json`. These are simulated examples, not production observations.
- `docs/service-contract.md` describes the service contract. The current implementation is stateless. A qualified review of the requested security layer and final remote deployment remains outstanding.
- `experiments/explain_tfidf.py` decomposes the TF-IDF logistic baseline's decision score into its intercept and feature contributions. A local run on the illustrative positive phrase produced a negative baseline prediction, which is useful for discussing errors. This explanation applies to that baseline and does not explain MARBERT's decision.
- The current offline suite passed 44 tests and Ruff on Legion. Live language compliance and integrated RAG behavior still need validation.
- The user ran the updated CLI on Elucidator with `--language en`. Qwen returned English themes. C007 was inaccurately called praise for local beauty despite criticizing schools and network service. C005 was assigned a corruption theme despite mainly discussing history and ethnic identity. The feature's latest GitHub Actions run (ID `52938227917`) passed.
- The version-aware 0.5.0 image build (run `52946146386`) and Project tests CI (run `52946110953`) passed for the versioned workflow commit. The image artifact is staged locally under `release/darija-demo-0.5.0/`. It has not been loaded on the VM.
- Added `experiments/benchmark_api.py` and `reports/api_latency.json`. This in-process API benchmark includes the full model registry and TestClient overhead, but excludes network sockets and upstream calls. Its latest local run produced mean request times of 222.8/337.9/762.2 ms for batch sizes 1/8/32.
- Reran the local test suite and Ruff after the benchmark helper change: 44 tests passed and Ruff reported no issues. The 0.5.0 image build and smoke test (Actions run `52946146386`) and Project tests (`52946110953`) passed. The artifact is staged locally and still needs VM loading on separate ports.
