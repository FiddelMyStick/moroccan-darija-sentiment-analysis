"""Record completed model comparisons in a local MLflow experiment."""

import argparse
import hashlib
import json

from darija_sentiment.baseline import ROOT
from darija_sentiment.paths import MODELS


def track_finetuned(mlflow, client, experiment_id, folder, include_checkpoint=False):
    metrics_path = folder / "metrics.json"
    result = json.loads(metrics_path.read_text(encoding="utf-8"))
    fingerprint = hashlib.sha256(metrics_path.read_bytes()).hexdigest()
    existing = client.search_runs([experiment_id], filter_string=f"tags.metrics_sha256 = '{fingerprint}'", max_results=1)
    if existing:
        return "already recorded"
    with mlflow.start_run(experiment_id=experiment_id, run_name="marbert-finetuned"):
        mlflow.set_tag("metrics_sha256", fingerprint)
        mlflow.log_params({key: result[key] for key in ("representation", "seed", "epochs", "batch_size",
                          "accumulation", "max_length", "learning_rate", "selection")})
        mlflow.log_param("train_split_sha256", result["split_sha256"]["train"])
        for split in ("validation", "test_holdout", "test_msac"):
            mlflow.log_metrics({f"{split}_macro_f1": result[split]["macro_f1"],
                                f"{split}_accuracy": result[split]["accuracy"]})
        mlflow.log_artifact(str(metrics_path))
        mlflow.log_param("checkpoint_location", "artifacts/experiments/marbert_finetuned/model")
        if include_checkpoint:
            mlflow.log_artifacts(str(folder / "model"), artifact_path="model")
    return "recorded"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--finetuned-only", action="store_true", help="Skip recording baseline runs again")
    parser.add_argument("--include-checkpoint", action="store_true", help="Copy the fine-tuned checkpoint into MLflow")
    args = parser.parse_args()
    import mlflow
    from mlflow import MlflowClient

    tracking = "sqlite:///" + (ROOT / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(tracking)
    client = MlflowClient()
    experiment = client.get_experiment_by_name("darija-sentiment")
    experiment_id = (experiment.experiment_id if experiment else client.create_experiment(
        "darija-sentiment", artifact_location=(ROOT / "artifacts/mlflow").as_uri()))
    for representation in (() if args.finetuned_only else ("tfidf", "word2vec", "marbert")):
        folder = MODELS / representation
        if not (folder / "metrics.json").exists():
            continue
        result = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
        for classifier, splits in result["classifiers"].items():
            with mlflow.start_run(experiment_id=experiment_id, run_name=f"{representation}-{classifier}"):
                mlflow.log_params({"representation": representation, "classifier": classifier,
                                   "train_split_sha256": result["dataset_split_sha256"]["train"]})
                for split, score in splits.items():
                    report = score["classification_report"]
                    mlflow.log_metrics({f"{split}_macro_f1": report["macro avg"]["f1-score"],
                                        f"{split}_accuracy": report["accuracy"]})
                mlflow.log_artifact(str(folder / "metrics.json"))
                mlflow.log_artifact(str(folder / f"{classifier}.joblib"))
                if (folder / "vectorizer.joblib").exists():
                    mlflow.log_artifact(str(folder / "vectorizer.joblib"))
    status = track_finetuned(mlflow, client, experiment_id, ROOT / "artifacts/experiments/marbert_finetuned",
                             args.include_checkpoint)
    print(f"Baseline tracking complete. Fine-tuned run {status}.")

if __name__ == "__main__":
    main()
