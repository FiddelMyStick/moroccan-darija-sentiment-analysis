# Project report support

The 1.0.0 source reorganizes offline tools and retains the existing model and serving behavior. The user confirmed functional acceptance of the 1.0.0 VM image. Its best-model image contains the fine-tuned MARBERT classifier. The full comparison setup described below contains ten models. Check `reports/final_acceptance.md` for the current release status.

## Objective

Build a file-based Moroccan Darija sentiment application. A user enters a YouTube URL or ID, selects a comment limit and receives positive/negative predictions, a video-level summary, model comparisons and a CSV export. Direct text input is also supported.

## Architecture

```mermaid
flowchart LR
    U[User] --> UI[Streamlit dashboard]
    UI --> API[FastAPI prediction service]
    API --> YT[YouTube Data API]
    YT --> API
    API --> P[Shared text normalization]
    P --> M[TF-IDF, Word2Vec and MARBERT models]
    M --> S[Selected prediction and majority vote]
    S --> UI
    API --> L[Prediction summary logs]
```

The API loads saved models at startup. The three baseline representations each use logistic regression, SVM and random forest. The demo also loads a fine-tuned MARBERT classification head. The model with the highest video-group validation macro F1 is selected for the headline result. Consensus counts all model votes and can tie.

The dashboard and API run as separate Compose services sharing one CPU image. The portable release includes model files and the Arabic encoder. The target demonstrated was Ubuntu x86-64 on the Docker VM. Training took place on Legion with the GTX 1660 Ti. CPU inference does not require that GPU.

## Data and evaluation

The canonical labeled sources include new YouTube annotations, legacy YouTube comments and MSAC. Normalized duplicate texts and conflicting labels are excluded. The split seed is 42. One annotator's examples form the holdout. YouTube training and validation are grouped by video where IDs are available.

| Split | Rows | Positive | Negative |
|---|---:|---:|---:|
| Train | 4,011 | 2,243 | 1,768 |
| Video-group validation | 1,085 | 582 | 503 |
| Annotator holdout | 573 | 222 | 351 |
| MSAC holdout | 394 | 195 | 199 |

The annotator holdout shares 105 video IDs with training. MSAC training and holdout come from the same corpus. Video-group validation is the main selection metric, and missing video IDs limit grouping. See `reports/dataset_manifest.json` for split hashes and source counts.

Three additional files were staged separately. Their 17,945 candidate rows were not used for retraining. Much of `new2.csv` overlaps the existing corpus. Political stance and dialect differences make the remaining labels uncertain for this task. See `reports/external_data_audit.json`.

## Model results

| Model | Validation macro F1 | Annotator holdout macro F1 | MSAC macro F1 |
|---|---:|---:|---:|
| Frozen MARBERT + logistic regression | 0.7298 | 0.6612 | 0.9188 |
| Fine-tuned MARBERT | 0.7428 | 0.6797 | 0.9136 |

Other baselines appear in `reports/model_comparison.md`. Fine-tuning improved validation and annotator holdout scores in this run, while MSAC declined slightly. The best checkpoint was from epoch 1 of three. The validation diagnostic corrected 72 errors and introduced 57. See `reports/finetune_comparison.md` and `reports/validation_diagnostics.json`.

## Demonstration evidence

The live Ubuntu 0.3.0 demo returned 20 predictions. The selected model gave 9 positive and 11 negative, matching the dashboard's 45% and 55%. Consensus gave 5 positive and 15 negative. The CSV included all ten model columns. This example verifies the workflow and export, with no independent labels to estimate accuracy.

## Limitations

- Latin Darija is passed through the normal tokenizer. No transliteration runs in production. A small experimental word mapper improved 4/8 to 7/8 on the same examples used to design it. Independent Latin labels are needed before adopting it.
- Short comments, sarcasm, mixed languages and emojis can be misclassified. Emoji slice F1 declined in the fine-tuning experiment.
- Only available top-level comments are fetched, up to the chosen limit. Results do not represent all viewers.
- The drift flags are preliminary aggregate indicators and can be noisy for small samples.
- The course's automated image publishing and deployment from a published image remain incomplete. The current demonstrated release uses a ZIP and a local Docker build.

## Optional extension

The 0.5.0 feature branch adds optional themes to the API and dashboard. The CLI in `experiments/rag_summary.py` retrieves representative comments and requests themes with evidence IDs from a local llama.cpp chat server. Numeric percentages remain the classifier's responsibility. Incoming comments can be Moroccan Darija in Arabic or Latin script; the current theme output choices are English and French. Live API/dashboard checks with Qwen2.5-7B Q4 succeeded for the optional path and unavailable-LLM fallback. On the API's fixed eight-comment retrieved sample, English represented five IDs and French represented four; uncertain or class-conflicting comments were omitted. Returned citations were valid and themes were manually judged supported in that sample, but earlier runs had invalid evidence references and theme quality/coverage varied. Dashboard manual text entry splits input on newlines, so a multiline comment changed a 10-comment test into 14 inputs; its theme coverage cannot be compared directly with the API run. RAG is integrated but experimental. Citation-ID validation does not verify semantic support, and none of these small checks establishes general accuracy.

## Serving and operations

The Streamlit dashboard calls the same FastAPI backend that programmatic clients can use. The backend fetches YouTube comments and runs preprocessing and prediction. The API exposes `GET /health`, `GET /stats` and `POST /v1/predict`. The latter accepts either `comments` or `video` with an optional `limit`. Show response examples from the running version.

MLflow records training experiments in local SQLite outside the serving containers. Request statistics and prediction summaries support monitoring. The drift script compares mean comment length, Arabic-script fraction and predicted positive rate with reference values. These are heuristic signals and can fluctuate substantially on small samples.

See `docs/supervisor-delivery-plan.md` for the presentation requirements, cost discussion, latency evidence and remaining measurements.

## Additional measurements and explainability

The CPU benchmark in `reports/prediction_latency.json` measured local fine-tuned inference on Legion using four Torch threads, one warmup and five repetitions. Mean times were 39.3 ms for one comment, 104.0 ms for eight and 305.6 ms for 32. These exclude model loading, HTTP, YouTube and LLM calls. Results may vary by machine and input.

The API benchmark in `reports/api_latency.json` measured local direct-text requests through FastAPI's TestClient with the full model registry. With four Torch threads, one warmup and five repetitions, mean request times were 222.8 ms for one comment, 337.9 ms for eight and 762.2 ms for 32. It includes preprocessing, prediction, API logging, response serialization and TestClient overhead. It excludes process startup, network sockets, YouTube and optional LLM calls.

`reports/drift_demo.json` shows synthetic reference-like and shifted summaries passed to the drift checker. The shifted example flags length, script and positive-rate changes. This illustrates the method and does not establish real production drift.

`experiments/explain_tfidf.py` decomposes the logistic baseline's score into an intercept and feature contributions. A positive example was classified negative by this baseline in a local run. Feature contributions describe the linear baseline only. Model voting and cited RAG themes do not explain the fine-tuned transformer's internal decision.
