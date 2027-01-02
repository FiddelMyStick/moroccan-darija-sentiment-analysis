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

### Session handoff

- Rewrote `docs/next-session-handoff.md` with the latest pushed development commit, reading order, verified evidence, remaining work and the user's report ownership preference.
- The user reports `darija-sentiment-0.4.0-best.zip` is in the VM home directory. Its current contents and checksum were not inspected. Preserve the existing working demo.

### Handoff continuation

- Read the complete current handoff and the Markdown files it names in the listed order. Reviewed root project/course notes, architecture, API, build, RAG, supervisor plan, work log and report evidence.
- Rechecked the local feature branch `feature/0.5.0-rag-dashboard` at `f35bef2`. The only local modifications are `docs/next-session-handoff.md` and this work log.
- Reran `python -m pytest -q` in the project `.venv`: 44 passed. Ruff passed for `darija_sentiment dashboard experiments tests`.
- The next external validation is the integrated dashboard and 0.5.0 packaging.
- Installed GitHub CLI 2.108.0 with WinGet on Legion. A public API query was rate-limited. The user authenticated through GitHub CLI on Legion and reported the feature branch's latest Actions run, ID `52938227917`, succeeded in 2m52s.
- The user ran the English-theme RAG test on Elucidator. Qwen returned English. C007 was inaccurately called appreciation for local beauty despite criticizing schools and network service. C005 was assigned a corruption theme despite its main historical and ethnic-identity subject. Output-language selection works on this sample; semantic grounding remains unreliable. Dashboard integration is still unverified.
- The VM archive listing confirms `darija-sentiment-0.4.0-best.zip` contains `darija-sentiment-0.4.0-best.tar.gz` and `compose.best.yaml`; SHA-256 is `dfb5049f17bfeb95b8433f1ed3679ad61eef18e4038073955726a93329d16fe0`. The 0.4.0 best-model API and dashboard are running on 8005/8505. VM also reports 0.2.0, 0.2.1 and 0.3.1 demo containers running on 8002/8502, 8003/8503 and 8004/8504. No containers were changed.
- Clarified that GitHub CLI is installed on Legion. Elucidator does not have `gh`. The user initially ran the authentication command on Elucidator, then successfully authenticated from Legion. The displayed token was redacted.
- The user reported GitHub Actions run `52938227917` for commit `f35bef2` succeeded in 2m52s.
- The user ran the English-theme RAG check on Elucidator. The output was English, with valid evidence IDs. C007 was incorrectly framed as appreciation despite criticizing schools and network service. C005's corruption theme did not match its main historical and ethnic-identity content. Language selection works for this run; theme grounding remains unreliable. Keep RAG experimental and validate dashboard integration separately.
- Inspected the already-open Remote Desktop window from Legion to Elucidator at its Tailscale address. The desktop was visible with the completed RAG output in PowerShell. Computer-use instructions allow visual inspection but prohibit entering commands in Windows terminal apps, so no remote input or machine changes were made.
- Committed and pushed the latest RAG, CI, VM archive and handoff notes as `a8e3f97` on the feature branch.
- Updated `build-best-demo.yml` to accept a validated semantic version and derive the image tag, archive name and Actions artifact name. Updated the Compose default image tag and release instructions for a 0.5.0 candidate. The pushed workflow change is validated by image build/smoke-test run `52946146386` and Project tests run `52946110953`.
- Confirmed the existing public model asset `best-model-0.4.0.zip` from release `model-0.4.0` with GitHub CLI. SHA-256 is `7e641a85c3adba8f48204cfb2b6ada8478e0e5c214e9485e9b9518996c17c798`. The workflow YAML parses locally. Neither local Docker installation nor a fresh model training run is needed for the image build; GitHub Actions builds the candidate and the existing Ubuntu VM loads it for validation.

### 0.5.0 image validation handoff

- Confirmed the version-aware workflow commit `5818929` is pushed on `feature/0.5.0-rag-dashboard`. GitHub Actions build run `52946146386` passed its container build and prediction smoke test; Project tests run `52946110953` also passed.
- Downloaded the temporary Actions artifact to `release/darija-demo-0.5.0/`. It contains `compose.best.yaml` and `darija-sentiment-0.5.0-best.tar.gz` (about 1.19 GB). Tarball SHA-256: `C6F784BAD53A1F57B16BDF701656C32029BAC585AED047D625246C8232B6E034`. It is not a registry image. The artifact has not been transferred to or loaded on the Ubuntu VM.
- Reran `python -m experiments.benchmark_api --output reports/api_latency.json` in the project `.venv`. Configuration: full model registry, four Torch threads, one warmup and five measured requests for each batch size. Means: 222.8 ms (1 comment), 337.9 ms (8), 762.2 ms (32). This FastAPI TestClient result includes preprocessing, inference, logging and response serialization, but excludes startup, network sockets, YouTube and LLM calls.
- Reran `python -m pytest -q`: 44 passed. Ruff passed for `darija_sentiment dashboard experiments tests`.
- The next VM check should preserve existing containers and use ports 8006/8506. Copy the tarball and Compose file into a new VM directory, verify the hash, load the image, start it with the port variables, and check health/direct-text/CSV. Keep RAG off unless an LLM endpoint reachable from the API container is verified. The user must run VM shell commands and provide output; no credentials should be pasted into chat.
- RAG remains experimental. The latest English output mischaracterized C007 and C005 despite valid evidence IDs. The user asked about using Gemini for this step; provide it a narrow task to review/improve retrieval/prompting/validation and return an auditable patch, while preserving the failure examples and not claiming semantic correctness from citation IDs alone.

### RAG theme-grounding review and SSH setup

- Configured SSH on Legion to `elucidator` (`100.120.66.126`) and `darija-vm` (`192.168.1.26` via `ProxyJump elucidator`) and verified both connections.
- Inspected the 8 retrieved comments from the 20-row `darija_predictions.csv` on Elucidator. Confirmed `C007` and `C005` are Arabic/Darija comments (not French/English); `C007` was a complaint misclassified as `Positive`, and `C008` is Latin Darija.
- Updated `make_messages` in `darija_sentiment/rag.py` to separate untrusted comments in `<comments_json>`, group into `positive_candidates`/`negative_candidates` without per-item `label` fields, require explicit-text summaries without inferring unstated causes, and omit conflicting comments rather than moving them across classes. Updated `tests/test_rag_summary.py`.
- Local offline checks passed: 7 tests in `tests/test_rag_summary.py`, 44 tests in `pytest -q`, and `ruff check`.
- Live check against Elucidator `local-model` (`Qwen2.5-7B-Instruct` Q4_K_M) on the 20-row CSV succeeded in both `--language en` and `--language fr` after the final prompt adjustment: `C007` and `C010` were omitted from `positive`, `C002`/`C004` were grouped cleanly (`"Praise for an individual"` in EN; `"Appréciation artistique"` for `C004` in FR), and `C005` was grounded (`"Criticism of cultural and historical claims"` in EN; `"Critique raciale et ethnique"` in FR). Two earlier intermediate runs failed `validate_summary` due to LLM non-determinism.
- Compared `Qwen3-14B-Q4_K_M` (`--reasoning-budget 0`) on the same 8-comment sample: it performed worse than `Qwen2.5-7B-Instruct` (hallucinated a positive theme for `C007` and returned empty `negative` in EN; ignored French output and misframed `C010` in FR). QLoRA is not justified without a task-specific theme dataset. Recorded details in `docs/rag-theme-grounding-review.md` without committing or pushing.
- Ran integrated API (`uvicorn`, `INCLUDE_FINETUNED=1`) and Streamlit dashboard (`AppTest`) checks against Elucidator `Qwen2.5-7B-Instruct` (`local-model`) for summary disabled, enabled EN, enabled FR, and unreachable-LLM fallback. API represented 5/8 retrieved IDs in EN and 4/8 in FR (omitting `C007`, `C010`, and `C008`); unavailable LLM returned HTTP 200 predictions with `summary_error` displayed as a dashboard warning. Dashboard `Comments` mode splits multi-line comments on newlines (`splitlines()`), turning 10 comments into 14 lines. The review and prompt changes were subsequently committed as `cded649`.
- Reviewed and documented the Gemini patch, reran Legion `.venv` checks (44 tests passed; Ruff passed), and committed/pushed it with updated evidence as `cded649`. Project tests run `52959003964` passed.
- Triggered the versioned best-model workflow for `0.5.1` using the verified `best-model-0.4.0.zip` asset. Actions run `52959106071` passed the container build and prediction smoke test and uploaded artifact `darija-sentiment-0.5.1-best`.
- Downloaded the 0.5.1 artifact to `release/darija-demo-0.5.1/`. It contains `darija-sentiment-0.5.1-best.tar.gz` (1,188,587,747 bytes) and `compose.best.yaml`. Archive SHA-256: `02A289951CD100ABC46F83A9B7ED67CF4E6F298CE8D9FEDDFC93C652A9EA685A`. The Compose file defaults to the 0.5.0 image tag, so launch 0.5.1 with `DEMO_IMAGE=darija-sentiment:0.5.1-best`. The artifact is staged on Legion and has not been transferred to or loaded on the VM.
- Created `docs/demo-quickstart.md`, a blank `release/darija-demo-0.5.1/.env.example`, and a portable `release/darija-demo-0.5.1.zip` containing the image tarball, Compose file, quickstart, and blank environment template. ZIP SHA-256: `E78ADC4C48629D39F21B023F99A69081AE5FD6C93167C73E4FDA54606C337728`. No real API key is bundled.
- The user loaded and started `darija-sentiment:0.5.1-best` on VM ports 8006/8506. `/health` returned `{"status":"ok","models_loaded":true}`. Existing 0.4.0/0.3.1/0.2.1/0.2.0 containers remain up on their prior ports. The dashboard video request returned HTTP 503. In `darija_sentiment/api.py`, this status means the YouTube API key is not configured; add it privately to the VM's local `.env` and recreate the API container. The LLM endpoint is also not bundled/configured, so generated themes need an endpoint reachable from the API container.

### API service access and LLM timeout follow-up

- User reports setting the VM YouTube key and Elucidator llama.cpp endpoint. Elucidator's server listens on `192.168.1.201:8080`, with Windows Firewall restricted to VM address `192.168.1.26`. User/Gemini report `/v1/models` at 3 ms and a tiny completion at 60 ms from the API container. llama.cpp needs manual restart after Elucidator reboots.
- User shared a 0.5.1 dashboard screenshot where the optional LLM summary showed plausible positive and negative themes with cited IDs and an evidence table. This is one user-reported sample; coverage and semantic accuracy still need review.
- Added optional `API_BEARER_TOKEN` protection to `/v1/predict` and `/stats`, leaving `/health` public for health checks. Dashboard reads the same token server-side and sends it only to the API. If unset, endpoints are unauthenticated and should be kept on a private network.
- Added per-request `X-YouTube-API-Key` override for video prediction, taking precedence over the server `.env` key. A regression test confirms the override reaches the YouTube fetcher and is not written to prediction logs.
- Replaced the fixed 120-second LLM timeout with `LLM_TIMEOUT_SECONDS` (valid values 1–300; default 45 seconds). Compose passes this setting.
- Updated service contract and quick start for 0.5.2, added blank tracked `deployment/env.example`, and updated the best-demo workflow artifact to include `QUICKSTART.md` and `.env.example`. No credentials or model weights were added.
- Local verification: pytest reports 47 passed; Ruff passes for `darija_sentiment dashboard experiments tests`; `git diff --check` passes. No 0.5.2 GitHub Actions run or VM deployment has occurred.
- Next: review the diff/workflow, commit and push the feature branch, run Project tests and build the 0.5.2 image artifact. Then deploy on new VM ports 8007/8507, set private `.env` values, and check direct text, bearer auth, dashboard video fetch, optional LLM summary and logs. Keep 0.5.1 running until 0.5.2 is proven.
- Follow-up: committed as `0fa524d` (`Add service token and request key support`) and pushed to `feature/0.5.0-rag-dashboard`. The current shell cannot find `gh`, so post-push Actions status has not yet been checked here. No VM files or containers were changed.
- User inspected the downloaded 0.5.2 workflow ZIP: it contains the 1,188,597,419-byte image tar, `QUICKSTART.md`, and `compose.best.yaml`, but not `.env.example`. Root cause is GitHub Actions artifact upload excluding hidden files by default. Fix the workflow to stage/upload visible `env.example` and update the guide to copy it to `.env`; rebuild artifact before deployment. User has not loaded the image or changed the VM.
- Fixed the workflow to stage and upload visible `env.example`; updated the quick-start/build notes. Reran local tests (47 passed), Ruff and `git diff --check`. This fix needs a commit/push and a fresh image artifact; the downloaded ZIP remains unchanged. User has not loaded the image or changed the VM.
- The packaging fix was pushed as `52d7264`. User downloaded the corrected four-file artifact, extracted it to `~/darija-demo-0.5.2`, loaded `darija-sentiment:0.5.2-best`, and started API/dashboard on 8007/8507. API health returned `{"status":"ok","models_loaded":true}`. User reports the 0.5.2 dashboard and optional RAG/LLM summary work; screenshot showed positive/negative themes with cited evidence. The 0.5.1 and older demo containers remain running.
- User verified API auth: unauthenticated POST `/v1/predict` returned 401; a request with the local bearer token returned 200 and one positive prediction for the supplied phrase. The token was entered at a hidden terminal prompt and was not included in the shared output. No secret values should be requested or printed.
- At this point the remaining item was Tailscale-only reachability; that check is now complete as recorded below. The dashboard has no login and the service is not public-ready.
- Bound the 0.5.2 Compose ports to `100.66.147.42` (the VM's Tailscale IP) and recreated only its API/dashboard. `docker compose ps` shows `100.66.147.42:8007->8000` and `100.66.147.42:8507->8501`; health returned OK after startup retries. UFW is inactive.
- Legion Tailscale address `100.98.156.43` successfully reached VM ports 8507 and 8007; direct LAN test `192.168.1.26:8507` failed as expected. User opened the dashboard over Tailscale and shared a live RAG result with positive/negative themes and cited comments. This remains one qualitative sample; some selected evidence was not represented in the themes.
- The older 0.5.1/0.4.0/0.3.1/0.2.x containers remain running with their original all-interface bindings. The Tailscale-only binding applies only to 0.5.2. Avoid using or exposing the older demo ports for the final demo; consider stopping them after the user is done comparing versions. The 0.5.2 service is not exposed on the VM's LAN address.
- Updated the tracked Compose template to accept `HOST_BIND_ADDRESS` (default `0.0.0.0`) and added it to `deployment/env.example`; updated quick-start/build notes with the VM tailnet IP. This makes the deployment setting reproducible in future artifacts. The current VM Compose file was manually bound to the literal `100.66.147.42`; it is not yet using the new variable-based template.

## 1.0.0 release preparation

- Created `release/1.0.0` from the validated feature branch. Grouped dataset collection and preparation under `data_tools`, training and evaluation under `training`, and Latin Darija experiments under `research`. Updated imports, command references and the migration guide.
- Kept the serving entry points and serialized model representation paths stable. Moved shared artifact locations into `darija_sentiment.paths` so inference no longer imports the training command module.
- Set package, API documentation and default image versions to 1.0.0. Added a build trigger for the `v1.0.0` tag while retaining manual workflow dispatch. The existing checkpoint and RAG behavior remain unchanged.
- Rewrote the current README, release guide, dashboard guide, demo plan and handoff. Archived the historical 0.3.1 release instructions under `docs/history/`.
- The 0.5.2 VM validation remains the latest live evidence. A 1.0.0 image build and VM acceptance are still pending. No datasets, weights or local environment values were added to Git.
- Release commit `adbd11f` passed [Project tests](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225299806) in 2m57s. Published `v1.0.0` on that commit. [Tagged Project tests](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225666019) passed in 2m48s and the [image build](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225665904) passed in 3m31s.
- GitHub lists `darija-sentiment-1.0.0-best` at 1.11 GB with artifact digest `sha256:70b677e96c4323453359819d8b5c401e5af1501fa9e36e7125f2891cfcaec491`. This digest identifies the Actions artifact, not the inner image tarball. The artifact is temporary. VM acceptance of 1.0.0 remains pending.

## Hosted versus standalone clarification

- The image includes application code and the fine-tuned sentiment checkpoint. Visitors to a hosted deployment need only a browser or an API client. YouTube retrieval and optional LLM themes depend on separately available services.
- Clarified both modes in `docs/demo-quickstart.md`. A read-only attempt to reach Archer from this session failed because the SSH alias did not resolve and the direct connection was denied by the environment. No VM changes were made. The 1.0.0 live acceptance check remains pending.

## 1.0.0 hosted acceptance

- The user loaded `darija-sentiment:1.0.0-best` on Archer and showed both containers running on ports 8008 and 8508. `/health` returned `status: ok` and `models_loaded: true`.
- The user confirmed the dashboard and requested functional checks worked. This includes text prediction, CSV export, video retrieval and optional theme generation. Individual result payloads were not provided for these checks.
- Updated the acceptance notes and handoff. The hosted arrangement uses Archer for the API and dashboard and Elucidator for optional Qwen themes. Functional acceptance does not establish public-service readiness.

## Visitor workflow clarification

- Added operator and visitor roles to `USER_GUIDE.md`, including the distinction between YouTube retrieval and optional theme generation. The existing service contract covers API details.

## Final repository handoff

- Updated current release notes, the course checklist, demo plan and report support to reflect user-confirmed 1.0.0 functional acceptance.
- Added `docs/report-handoff.md` as the reading order and evidence map for the colleague preparing the report and slides. Historical notes retain their original dates and context.
- The release branch descends from `main` and can be fast-forwarded. The `v1.0.0` tag identifies the original tested application commit. Subsequent documentation commits do not change that image.
