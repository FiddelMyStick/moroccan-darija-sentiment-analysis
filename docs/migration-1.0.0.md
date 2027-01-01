# Moving to 1.0.0

The serving entry points remain `darija_sentiment.api`, `darija_sentiment.predict` and `dashboard/app.py`. Model representation classes retain their import paths so saved model files can still resolve them.

Offline commands now live in groups. Update scripts that invoke the old module paths using the table below.

| Previous module under `darija_sentiment` | 1.0.0 module under `darija_sentiment` |
|---|---|
| `dataset`, `collect_supplement`, `label_collection`, `import_candidates`, `corpus_audit` | `data_tools.dataset`, `data_tools.collect_supplement`, `data_tools.label_collection`, `data_tools.import_candidates`, `data_tools.corpus_audit` |
| `train_models`, `finetune`, `compare`, `track_runs`, `diagnose`, `video_evaluation` | `training.train_models`, `training.finetune`, `training.compare`, `training.track_runs`, `training.diagnose`, `training.video_evaluation` |
| `latin_experiment`, `variation_check` | `research.latin_experiment`, `research.variation_check` |

Shared model locations are available in `darija_sentiment.paths`. Training, prediction and saved model formats are unchanged by this reorganization.
