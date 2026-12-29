# Project report support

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

An experimental CLI in `experiments/rag_summary.py` retrieves representative comments from the predicted classes in an exported CSV. It can request themes with evidence IDs from a local llama.cpp chat server. Numeric percentages remain the classifier's responsibility. Retrieval and a mocked response passed locally. Live LLM generation and dashboard integration remain untested and are outside the validated release.
