# RAG theme-grounding review and fix

Date: 2026-12-31
Branch: `feature/0.5.0-rag-dashboard` (based on `05f0b82`, uncommitted local review patch)

## 1. Environment and SSH access

- Configured SSH on Legion (`C:\Users\Legion\.ssh\config`) and verified connectivity to:
  - `elucidator` (`100.120.66.126`, user `Elucidator`)
  - `darija-vm` (`192.168.1.26`, user `archer`, via `ProxyJump elucidator`)
- Verified `llama.cpp` on Elucidator (`http://127.0.0.1:8080/v1/models`) serving `local-model` (`7.6B`, `Q4_K - Medium`, `n_ctx: 8192`).

## 2. Why excluding non-Darija comments is not the fix

Inspection of the 8 retrieved comments from the 20-row `darija_predictions.csv` on Elucidator showed:

- **`C007`** (predicted `Positive`) is Arabic/Darija complaining about disasters, schools covered with plastic sheeting, and poor network service. It is **not** a foreign-language comment; it was misclassified by the sentiment model, and the LLM anchored on `"label": "Positive"` to invent a positive theme.
- **`C005`** (predicted `Negative`) is a long Arabic historical/identity discussion about North Africa and Amazigh/Arab identity.
- **`C008`** (predicted `Negative`) is Latin Darija (`kifach ... f had L'blad`).

Filtering out non-Arabic-script comments would **not** have prevented the `C007` or `C005` failures, and would discard Latin Darija (`C008`) and mixed-language Moroccan comments. Sentiment prediction and comment pulling were left unchanged.

## 3. Proposed change and remaining risk

Changed `make_messages` in [darija_sentiment/rag.py](file:///C:/Users/Legion/Desktop/projet_s6/darija_sentiment/rag.py) and updated [tests/test_rag_summary.py](file:///C:/Users/Legion/Desktop/projet_s6/tests/test_rag_summary.py):

- **Untrusted-data separation:** Wrapped the user payload in `<comments_json>...</comments_json>` with explicit instructions to treat comments strictly as data and ignore any embedded instructions.
- **Removed per-item `"label"` badges:** Grouped evidence into `positive_candidates` and `negative_candidates` (`{"id", "text"}` only) so the 7B model is less biased to rationalize a noisy classifier label.
- **Conservative grounding & omission rules:** Required each theme to summarize only what the cited comments explicitly state (no inferring unstated causes or reframing complaints as praise), and instructed the model to omit conflicting comments completely rather than moving them across classes or forcing a theme.

**Remaining risk:** Small quantized local models (7B Q4) remain non-deterministic. They can still misinterpret sarcasm or Latin Darija, or occasionally emit cross-class/empty evidence references (which `validate_summary` rejects, triggering the API's graceful fallback). Keep RAG opt-in and experimental.

## 4. Verification

### Offline tests and lint (Legion `.venv`, fake LLM responses)

- `.\.venv\Scripts\python.exe -m pytest -q tests/test_rag_summary.py`: **7 passed**
- `.\.venv\Scripts\python.exe -m pytest -q`: **44 passed**
- `.\.venv\Scripts\python.exe -m ruff check darija_sentiment dashboard experiments tests`: **All checks passed**

*(Offline tests verify prompt construction, schema, and evidence-ID validation only; they do not establish semantic correctness.)*

### Live comparison: Qwen2.5-7B-Instruct vs. Qwen3-14B (20-row `darija_predictions.csv`)

Tested via `experiments.rag_summary` over SSH tunnels to Elucidator on the exact same 8 retrieved comments:

- **`Qwen2.5-7B-Instruct-Q4_K_M` (`local-model` on port `8080`):**
  - **English (`--language en`, final prompt):** Succeeded and produced:
    - `positive`: `"Praise for an individual"` (`["C002", "C004"]`) — mislabeled complaints `C007` and `C010` were both **omitted**.
    - `negative`: `"Criticism of corruption and mismanagement"` (`["C001"]`), `"Criticism of cultural and historical claims"` (`["C005"]`), `"Criticism of government policies and perceived discrimination"` (`["C006"]`) — `C008` (short/ambiguous Latin Darija) was omitted.
  - **French (`--language fr`, final prompt):** Succeeded and produced French themes:
    - `positive`: `"Appréciation artistique"` (`["C004"]`) — `C007` and `C010` omitted.
    - `negative`: `"Critique raciale et ethnique"` (`["C005"]`), `"Critique des élites et des politiciens"` (`["C001"]`), `"Critique de la politique linguistique"` (`["C006"]`) — `C008` omitted.
  - *(Note: two intermediate `en` runs before adding the explicit "do not move across classes" rule failed `validate_summary` due to LLM non-determinism.)*

- **`Qwen3-14B-Q4_K_M` (temporary server on port `8081`, `--reasoning-budget 0`):**
  - **English (`--language en`):** Returned `"Appreciation for a person's natural talent"` for `C007` (failed: `C007` is a complaint) and `"negative": []` (omitted all negative comments).
  - **French (`--language fr`):** Ignored the French language instruction (returned English themes) and framed `C010` as `"Expression of hope for a better life abroad"` (failed: `C010` complains about corrupt officials forcing emigration).

**Precision/coverage tradeoff and QLoRA assessment:**
- Stricter omission rules trade **coverage** (omitting mislabeled `C007`/`C010` and ambiguous Latin Darija `C008`) for **precision** on the remaining cited themes.
- `Qwen2.5-7B-Instruct` outperformed `Qwen3-14B` (`--reasoning-budget 0`) on this fixed sample in both `en` and `fr`.
- **No QLoRA fine-tuning** is warranted: there is no labeled Darija theme-extraction dataset to train/evaluate on, and prompt/data-framing changes already addressed the observed `C007`/`C005` failures on `Qwen2.5-7B-Instruct`.

### Integrated API and dashboard check (`Qwen2.5-7B-Instruct`, `local-model`)

Ran live `uvicorn darija_sentiment.api:app` (`INCLUDE_FINETUNED=1`) and `dashboard/app.py` (via `streamlit.testing.v1.AppTest`) against Elucidator's `Qwen2.5-7B-Instruct` (`http://127.0.0.1:8080` via SSH tunnel) using the 10-comment `darija_predictions.csv` batch:

- **API `/v1/predict` (exact 8 retrieved IDs: `C010, C002, C004, C007, C005, C001, C006, C008`):**
  - **Summary disabled (`generate_summary=false`):** HTTP 200, `marbert_finetuned/head` (`6` positive, `4` negative), no `generated_summary` or `summary_error`.
  - **Summary enabled, English (`theme_language="en"`):** HTTP 200, **5 of 8** retrieved IDs represented (`C001, C002, C004, C005, C006`), **0 invalid citations**. `C007` and `C010` (mislabeled complaints) and `C008` (Latin Darija) were omitted; all returned themes matched their cited text.
  - **Summary enabled, French (`theme_language="fr"`):** HTTP 200, **4 of 8** retrieved IDs represented (`C001, C004, C005, C006`), **0 invalid citations**. Themes were in French and matched their cited text, though `C005`'s `"Critique raciale et ethnique"` simplifies a broader historical/identity argument and requires human review.
  - **Unavailable LLM fallback (`LLM_BASE_URL` unreachable):** HTTP 200, all 10 predictions returned (`6` positive, `4` negative), `generated_summary` omitted, `summary_error` returned (`"The optional LLM summary could not be completed. Predictions are still available."`).
- **Dashboard (`dashboard/app.py` calling live `uvicorn`):**
  - **Disabled / EN / FR / Unavailable LLM:** All 4 runs completed with 0 Streamlit errors. Disabled showed metrics/predictions with no theme section; EN and FR rendered `"LLM theme summary"` with **6 of 8** retrieved IDs represented and **0 invalid citations**; unavailable LLM rendered the `summary_error` warning while keeping predictions visible.
  - **Observed UI limit:** Dashboard `Comments` mode splits input on newlines (`splitlines()`), so `C005`'s embedded newlines split 10 comments into 14 lines (`C001..C014`) when pasted into the text box, unlike the JSON API.

## 5. Next steps for Codex

- Review `git diff` on `darija_sentiment/rag.py` and `tests/test_rag_summary.py`.
- Decide whether to run an integrated API + dashboard RAG check against Elucidator before committing/pushing `feature/0.5.0-rag-dashboard`.
