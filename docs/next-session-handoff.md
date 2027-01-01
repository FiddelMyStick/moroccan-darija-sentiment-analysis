# Prompt for the next Codex session

Continue my Moroccan Darija YouTube sentiment analysis project as my engineering colleague. Work in `C:\Users\Legion\Desktop\projet_s6` on Legion. Inspect the working tree before editing. Give me numbered steps when I need to operate another machine. Keep a record of what changed, where, why, and what was verified for my colleagues.

## Goals and constraints

We have about two days for development, then stop. My colleagues prepare the report and presentation. Supply accurate Markdown evidence for their 20–30 page report and 15-minute presentation with demo. Prioritize working software and reproducible evidence over cosmetic expansion. The product is a stateless prediction service with an optional dashboard. I do not want account management or persistent user sessions for this scope.

Never access the D: drive. It contains my Arch Linux BTRFS installation. Stay inside the Legion project workspace unless I explicitly authorize another location. Do not print secrets or .env contents. Do not load whole large JSON, JSONL, CSV, ARFF, logs, notebooks, model weights or archives into context. Inspect names, sizes, schemas and at most the first 10 lines or rows. Use scripts for aggregate counts without printing records.

Keep version work on branches and main stable until acceptance. Avoid destructive cleanup. Do not commit raw datasets, model weights, private environment files or logs. Ask me before actions outside the authorized scope. Record failures as well as successes.

## Read these local files first

1. `README.md`, `USER_GUIDE.md`, `RELEASE.md` for the app and portable demos.
2. `project_handoff_prompt.md` and `course_pipeline_and_resources_addendum.md` for the original project and course requirements. These are historical and may include obsolete plans.
3. `docs/project_history.md`, `docs/work-log.md`, `docs/build-and-release.md`, `docs/rag-dashboard.md`, `docs/service-contract.md` and `docs/supervisor-delivery-plan.md` for milestones, deployment and current decisions.
4. `reports/report_support.md`, `reports/course_delivery_checklist.md`, `reports/final_acceptance.md`, `reports/demo_plan.md`, `reports/finetune_comparison.md` and `reports/model_comparison.md` for evidence and limitations. Prefer newer verified results when older notes disagree.
5. Inspect `darija_sentiment/`, `dashboard/`, `experiments/`, `tests/`, `compose*.yaml`, Dockerfiles and `.github/workflows/` as needed. Inspect code and tests before changing behavior.

## Product and architecture

The user pastes a YouTube URL or ID, the FastAPI backend fetches available top-level comments, normalizes Darija, runs saved models and returns per-comment labels and aggregate percentages. The Streamlit dashboard calls that same API. Direct text input, consensus and CSV export are supported. The API contract is documented in `docs/service-contract.md`. Keep the service and dashboard as two ways to use the same backend. MLflow tracks training experiments locally in SQLite outside serving containers.

Training compared TF-IDF, Word2Vec, frozen MARBERT and fine-tuned MARBERT. The best selected model is `marbert_finetuned/head`. In one run video-group validation macro F1 was 0.7428 versus 0.7298 for frozen MARBERT + logistic regression. Annotator holdout F1 was 0.6797. Video-group validation better represents unseen videos. The annotator holdout shares some video IDs with training. MSAC is a related corpus with its own holdout. No supervisor target threshold is recorded. Do not claim live prediction percentages are accuracy.

Canonical annotations are under `data/annotations/`, with anonymized annotator IDs. Data preparation removes normalized duplicates and conflicting labels. Latin Darija, sarcasm, mixed languages and mixed sentiment remain limitations. Current normalization preserves French and English text. The legacy collector filtered detected French/English, which can also lose useful mixed-language examples. The experimental Latin mapper is not enabled in production.

## Machines and existing demo

- Legion is the development machine with GTX 1660 Ti, Conda environments including `torch_gpu`, and the project `.venv` used for tests. The fine-tuned checkpoint exists locally under `artifacts/experiments/marbert_finetuned/model`.
- Elucidator is the tower with RTX 5070 Ti and MSYS2 llama.cpp. Qwen2.5-7B-Instruct Q4 was tested locally at `http://127.0.0.1:8080` with alias `local-model`. Loopback refers to the calling machine. A checkout and CSV exist at `C:\Users\Elucidator\Desktop\darija-rag-check` on the tower.
- The Ubuntu VM has Docker Compose, about 99 GB root disk and LAN address 192.168.1.26. The user previously reported the 0.4.0 best-model dashboard on ports 8005/8505 and older demos on 8002–8004/8502–8504. Do not assume current status without the user's latest `docker compose ps` output. Preserve existing demos.
- The older VM ZIP `darija-sentiment-0.4.0-best.zip` was inspected: it contains a Docker image tarball and `compose.best.yaml`, SHA-256 `dfb5049f17bfeb95b8433f1ed3679ad61eef18e4038073955726a93329d16fe0`.
- The final 0.5.1 portable package is staged on Legion at `release/darija-demo-0.5.1.zip`, alongside its expanded files under `release/darija-demo-0.5.1/`. It contains `QUICKSTART.md`, blank `.env.example`, `compose.best.yaml`, and the image tarball. ZIP SHA-256 is `E78ADC4C48629D39F21B023F99A69081AE5FD6C93167C73E4FDA54606C337728`. The image is loaded and running on the VM at 8006/8506.

## Repository and release state

Public repo is https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis . Main is the stable 0.4.0 baseline. The last pushed development branch is `feature/0.5.0-rag-dashboard` at `5818929`. GitHub Actions run `52946146386` built and smoke-tested the 0.5.0 image, and Project tests run `52946110953` passed. Historical `snapshot-v*` tags are reconstructed anonymized source snapshots, not original commits.

The best-model bundle is in the `model-0.4.0` GitHub Release. The `Build best-model demo image` workflow accepts a semantic-version input, downloads the model with SHA-256 verification, builds and smoke-tests the image, and exports a temporary Actions artifact. The RAG prompt update was built as `darija-sentiment:0.5.1-best` in run `52959106071`; its artifact is staged at `release/darija-demo-0.5.1/`. Archive SHA-256 is `02A289951CD100ABC46F83A9B7ED67CF4E6F298CE8D9FEDDFC93C652A9EA685A`. The user loaded it on the VM, where it runs on ports 8006/8506 alongside 0.4.0 and older demos. Set `DEMO_IMAGE=darija-sentiment:0.5.1-best` when using its Compose file because the default Compose tag is still 0.5.0. Regular CI tests source and builds a development image without weights. Registry publishing and deployment from a registry remain incomplete. Do not call a temporary artifact a published registry image.

## Latest work and evidence

- The 0.5.0 feature branch adds optional RAG to the API and dashboard. Retrieval uses character TF-IDF similarity to each predicted class centroid, selecting up to four comments per class. The LLM generates themes with evidence IDs. The classifier determines percentages. Invalid IDs are rejected, but semantic correctness is not guaranteed.
- The current local worktree has an uncommitted RAG prompt/test patch from Gemini and `docs/rag-theme-grounding-review.md`. The prompt removes per-comment predicted-label fields, explicitly treats comments as untrusted data and asks the model to omit class-conflicting comments. Gemini reported 7 focused and 44 full tests passing, plus Ruff passing. Do not discard these edits.
- Live Qwen2.5-7B Q4 comparison and integrated API/dashboard checks are recorded in `docs/rag-theme-grounding-review.md`. The API represented 5/8 retrieved IDs in English and 4/8 in French; valid citations and manually supported themes were observed in this small sample. C007/C010 and Latin-Darija C008 were omitted. Dashboard unavailable-LLM fallback preserved predictions. Dashboard manual Comments input splits on newlines; the test converted 10 comments into 14 input lines, so its coverage counts are not comparable to the API run. Themes currently output in English or French; these are output languages, not input-language filters. RAG is integrated but experimental and not a claim of general semantic accuracy.
- `experiments/benchmark_prediction.py` measured local fine-tuned inference on Legion CPU with four Torch threads, one warmup and five repetitions. Means were 39.3 ms for 1 comment, 104.0 ms for 8 and 305.6 ms for 32. See `reports/prediction_latency.json`. Startup, HTTP, YouTube and LLM time are excluded.
- `experiments/benchmark_api.py` measured local direct-text API requests through FastAPI TestClient with the full model registry. The rerun means were 222.8 ms for 1 comment, 337.9 ms for 8 and 762.2 ms for 32. See `reports/api_latency.json`. The benchmark excludes process startup, network sockets, YouTube and LLM.
- `experiments/monitoring_demo.py` exercised the drift rules with synthetic reference-like and shifted summaries. Results are in `reports/drift_demo.json`. The shifted scenario flagged length, script and positive-rate changes. These are simulated data.
- `experiments/explain_tfidf.py` decomposes the TF-IDF logistic baseline's score into intercept and feature contributions. This is a baseline explanation and does not explain MARBERT's decision. A local illustrative positive phrase was classified negative by the baseline.
- The current local suite passed 44 tests and Ruff after adding the API benchmark helper. The API benchmark was rerun with four Torch threads, one warmup and five repetitions; its result is in `reports/api_latency.json`.
- GitHub Actions run `52946146386` built and smoke-tested the 0.5.0 best-model image. Project tests run `52946110953` passed. These runs correspond to the version-aware workflow commit `5818929`.

## Next development steps

1. Review the uncommitted Gemini RAG patch and integration evidence in `docs/rag-theme-grounding-review.md`. Keep the theme feature opt-in and experimental. Preserve prediction behavior and graceful fallback when the LLM is unavailable.
2. The user reports 0.5.1 is running on the VM with health OK and prior versions intact. The video test returned HTTP 503. The API source returns 503 when `YOUTUBE_API_KEY` is not configured; the key is intentionally absent from the image. Have the user create a private VM-local `.env` from `.env.example`, recreate the API container, and retest video. For live RAG, configure an LLM endpoint reachable from the API process; the image includes the feature but not the Qwen server/model.
3. Commit `cded649` passed Project tests run `52959003964`; the 0.5.1 image build and prediction smoke test passed run `52959106071`. Registry publishing remains incomplete.
4. The local direct-text API benchmark is complete. Current timings and scope are in `reports/api_latency.json`; do not describe TestClient timings as network latency.
5. The user reports a GUI RDP session to Elucidator is available from Legion. Use it only for visual observation; the current tool instructions prohibit typing terminal commands into Windows apps. Ask the user to run commands and paste outputs. Never request credentials in chat.
6. The user can run this on Elucidator if another CLI RAG check is needed:

   ```powershell
   cd "$env:USERPROFILE\Desktop\darija-rag-check"
   git pull --ff-only
   conda run -n darija-rag python -m experiments.rag_summary --csv darija_predictions.csv --base-url http://127.0.0.1:8080 --model local-model --language en --output real-rag-result.json
   Get-Content -Raw -Encoding UTF8 real-rag-result.json
   ```

7. Keep the service stateless. The user intends a final VM demo over existing Tailscale after development. Do not claim public readiness or a completed security assessment.
8. Update `docs/work-log.md`, `reports/report_support.md`, `reports/course_delivery_checklist.md` and this handoff with exact commands, outcomes, versions, limitations and remaining work. Give colleagues evidence for architecture, data, metrics, costs, drift, latency, explainability and RAG. Report and presentation writing belong to them.

## Working style

Use offline tests and fake LLM responses where appropriate. Distinguish locally verified behavior, user-reported VM results and untested plans. Keep generated summaries optional and predictions usable when generation fails. Do not invent metrics, cost estimates or supervisor requirements. Explain tradeoffs and challenge unnecessary complexity. Ask for physical actions in small numbered steps.

## Current continuation state (0.5.2 work, 2026-12-30)

The user reports that the 0.5.1 VM demo works and shared a plausible RAG screenshot. Treat this as one successful example, not a reliability claim. The evidence table shows cited comments; at least one item is present in the evidence selection but absent from the themes, so coverage remains partial. Preserve RAG as optional and experimental.

Gemini/user reports that Elucidator's llama.cpp server is bound to `192.168.1.201:8080` and the firewall allows only VM `192.168.1.26`; `/v1/models` was 3 ms and a tiny chat completion 60 ms from the API container. The process is not persistent after reboot. User set the VM YouTube key privately and configured `LLM_BASE_URL=http://192.168.1.201:8080`, `LLM_MODEL=local-model`.

The 0.5.2 implementation was committed as `0fa524d` and pushed with handoff update `7645146` on `feature/0.5.0-rag-dashboard`:
- `API_BEARER_TOKEN` optionally protects `/v1/predict` and `/stats`; `/health` stays public. The dashboard forwards the shared token server-to-server. This is not user identity or per-user quota. If blank, use only a trusted/private network.
- `X-YouTube-API-Key` overrides the server key for one request; a regression test checks it does not enter prediction logs.
- `LLM_TIMEOUT_SECONDS` accepts 1–300 seconds, default 45.
- Compose and docs are updated. The user inspected the 0.5.2 artifact and found that GitHub Actions omitted hidden `.env.example`; the workflow now packages the tracked template as visible `env.example`. Rebuild before deployment. Expected artifact: image tar, Compose, `QUICKSTART.md`, and `env.example`.
- Local tests: 47 passed; Ruff passed; `git diff --check` passed. User downloaded a corrected artifact after the workflow fix and deployed it; API health is OK and authenticated prediction returned 200 while unauthenticated prediction returned 401.

0.5.2 is running on VM ports 8007 (API) and 8507 (dashboard), bound only to Tailscale IP `100.66.147.42`. Legion (`100.98.156.43`) reached both ports over Tailscale; `192.168.1.26:8507` failed. API auth was smoke-tested: no token -> 401; token -> 200. User reports dashboard RAG/LLM works and shared a screenshot with themes/citations; this is one qualitative sample and RAG stays experimental. UFW is inactive. Older 0.5.1/0.4.0/0.3.1/0.2.x ports still bind all interfaces, so final-demo access must use only 0.5.2 and avoid old ports. The tracked `compose.best.yaml` now supports `HOST_BIND_ADDRESS` (default `0.0.0.0`); current VM compose was manually edited to the literal tailnet IP and should be kept in sync if this deployment is recreated. Keep all real `.env` values on VM and never ask the user to paste them. API clients send `Authorization: Bearer ...`; caller-owned YouTube keys use `X-YouTube-API-Key`.
