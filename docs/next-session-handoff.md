# Prompt for the next Codex session

Continue my Moroccan Darija YouTube sentiment analysis project as my engineering colleague. Work in the Legion workspace `C:\Users\Legion\Desktop\projet_s6`. Give me clear numbered steps whenever physical actions on another machine are needed. Keep progress and file purposes recorded in `docs/work-log.md` and report material in `reports/report_support.md`. Evaluate evidence independently and explain limitations.

## Urgent supervisor delivery update

I have two days for development. Colleagues will prepare the 15-minute presentation and 20–30 page report with bibliography. Give them accurate Markdown evidence. Read `docs/supervisor-delivery-plan.md` first for the supervisor's questions, evidence, decisions and priorities. The delivery plan supersedes older status notes below. The user clarified that sessions means accounts and authentication and does not want account management for this stateless service.

Read `docs/service-contract.md` for the API contract. The current local changes add explicit English/French theme selection, a repeatable local inference benchmark and a synthetic drift demonstration. Results are in `reports/prediction_latency.json` and `reports/drift_demo.json`. Check the working tree before continuing. No public deployment has been validated. The requested security layer and remote deployment require separate review.

The latest live Qwen test returned Chinese themes and still grouped unrelated comments. The prompt leaves the output language unspecified. Do not describe the RAG summary as validated. Prioritize the working 0.4.0 demo and report. Treat my suggestions about public APIs, additional microservices and sessions as options to evaluate. The current Streamlit dashboard already calls the FastAPI backend, which fetches YouTube comments. Clarify what the supervisor means by sessions. Record actual results and remaining gaps.

Required presentation topics include audience and purpose, target metrics and baseline comparison, architecture, MLflow outside serving containers, UI and API endpoints, RAG value, ingestion concerns, explainability, costs, data preprocessing, drift examples and latency. Prepare a reproducible demo and bibliography. The requested security assessment remains a separate outstanding review. Avoid claiming unmeasured results.

## First read

Read the root Markdown files, especially `README.md`, `USER_GUIDE.md`, `RELEASE.md`, `project_handoff_prompt.md` and `course_pipeline_and_resources_addendum.md`. The last two describe the original goals and course requirements and may contain historical assumptions.

Then read `docs/project_history.md`, `docs/work-log.md`, `docs/build-and-release.md`, `docs/rag-dashboard.md`, and the Markdown files under `reports/`, especially `final_acceptance.md`, `course_delivery_checklist.md`, `demo_plan.md`, `report_support.md` and `finetune_comparison.md`. Treat older status statements as historical until verified. Inspect the current branch and working tree before editing.

Do not read whole large JSON, CSV, JSONL, ARFF, logs, notebooks, model files or archives into context. Inspect filenames, sizes, schemas and at most the first 10 lines or rows when needed. Use scripts for aggregate counts without printing records. Do not display secrets or contents of .env. Never access the D: drive, which contains my Arch Linux BTRFS system. Keep work within the Legion project workspace unless I explicitly authorize another location.

## Project and resources

The end-user flow is paste a YouTube URL or ID, fetch comments, normalize Moroccan Darija, predict positive/negative per comment, display percentages, comparison/consensus where multiple models are available, and export CSV. Direct text input also works. An optional RAG feature retrieves representative comments and asks a local LLM for themes with evidence IDs. The classifier determines percentages.

The source is `darija_sentiment/`, Streamlit is `dashboard/`, tests are `tests/`, and offline experiments are in `experiments/`. Data preparation uses the canonical annotations in `data/annotations/`, older labels and MSAC. Annotator IDs are anonymized. Training compared TF-IDF, Word2Vec, frozen MARBERT and fine-tuned MARBERT. The selected best model is `marbert_finetuned/head`. Video-group validation is more informative for unseen videos than the annotator holdout. Latin Darija and mixed sentiment remain limitations.

Legion is the development machine with a GTX 1660 Ti and Conda environments including `torch_gpu`. The project also has a local `.venv` used for tests. Elucidator is my tower with an RTX 5070 Ti and MSYS2 llama.cpp. Its server has been tested locally at `http://127.0.0.1:8080` with model alias `local-model` using Qwen2.5-7B-Instruct Q4. Loopback refers to the machine running the caller. Ubuntu VM has Docker Compose and about 99 GB root disk, with LAN address 192.168.1.26. I can run commands on it and paste outputs. The VM has no need for Conda for the portable demo.

## Repository and releases

Public repository is https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis . Main is the stable 0.4.0 baseline. Work for 0.5.0 is on `feature/0.5.0-rag-dashboard`. Check actual status and CI before assuming anything was pushed. Keep version work on branches, and merge only after validation. Older `snapshot-v*` tags are reconstructed anonymized source snapshots, not original historical commits. The best-model bundle is published in GitHub Releases under `model-0.4.0`. Build workflow `Build best-model demo image` downloads the ZIP with a checksum, builds and smoke-tests a Docker image, and uploads a temporary Actions artifact. It does not publish to a registry. The validated VM demo is `darija-sentiment:0.4.0-best` on ports 8005/8505. The full earlier 0.3.1 demo has ten models; the best-only image has one.

## Latest work and limits

The 0.5.0 branch includes optional RAG in the API and dashboard. `darija_sentiment/rag.py` retrieves up to four comments per predicted class using character TF-IDF similarity to the class centroid. It validates JSON shape and citation IDs. `experiments/rag_summary.py` accepts a CSV with Comment and Selected prediction columns. The local Qwen smoke test on four synthetic comments passed. On a real 20-row export, it returned valid IDs but grouped unrelated comments and trusted questionable predicted labels. The latest local prompt asks it to read each comment, skip unclear or conflicting predictions, and group only supported topics. Tests cover prompt content and omission behavior using a fake response. This does not prove semantic accuracy. Check the latest change live before releasing.

## Remaining steps

1. On Elucidator, update the feature checkout after changes are pushed. Keep llama-server running and rerun the real CSV check using the commands below. Compare themes with their cited comments. If still unreliable, document limitations and keep optional summaries off by default. Do not spend excessive time tuning.

   ```powershell
   cd "$env:USERPROFILE\Desktop\darija-rag-check"
   git pull --ff-only
   conda run -n darija-rag python -m experiments.rag_summary --csv darija_predictions.csv --base-url http://127.0.0.1:8080 --model local-model --output real-rag-result.json
   Get-Content -Raw -Encoding UTF8 real-rag-result.json
   ```

2. Run offline tests and Ruff on Legion. Confirm GitHub Actions on the feature branch. Validate the integrated API/dashboard with a reachable local LLM endpoint and check the fallback when generation fails. The VM currently runs 0.4.0 and has no RAG. Plan the actual runtime placement of the LLM before claiming a working VM RAG demo.
3. Once validated, prepare the 0.5.0 image build and release workflow with an explicit version tag, existing verified checkpoint bundle and smoke test. Check the workflow artifact and launch the new image alongside the working VM demo on unused ports. Verify health, prediction, CSV, optional summary and error fallback. Do not overwrite the working demo.
4. Review course requirements against actual evidence. MLflow tracking, tests, Docker/Compose, CI builds, logging and drift exist. Automated registry publishing is still incomplete. Decide whether registry publishing is required for the course and document the actual status. Do not claim temporary artifacts are published images. Finish the report support, diagrams, demo script and delivery checklist.
5. After final acceptance, arrange the lasting VM demo and verify access from my own devices over my existing Tailscale connection. Keep main stable until acceptance. Record commands, outcomes, versions and remaining limitations in the work log.

## Working conventions

Use offline tests with fake LLM responses. Keep generated summaries optional and predictions available if generation fails. Treat comments as untrusted data. Do not commit keys, private environment files, raw large data, weights or runtime logs. Avoid opening large files in full. Preserve existing model assets and avoid destructive cleanup. Tell me clearly what was verified locally, what I verified on the VM, and what remains untested. Update the work log as you go.
