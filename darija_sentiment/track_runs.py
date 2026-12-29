"""Record completed model comparisons in a local MLflow experiment."""

import json

from .baseline import ROOT
from .train_models import MODELS


def main():
    import mlflow
    from mlflow import MlflowClient

    tracking = "sqlite:///" + (ROOT / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(tracking)
    client = MlflowClient()
    experiment = client.get_experiment_by_name("darija-sentiment")
    experiment_id = (experiment.experiment_id if experiment else client.create_experiment(
        "darija-sentiment", artifact_location=(ROOT / "artifacts/mlflow").as_uri()))
    for representation in ("tfidf", "word2vec", "marbert"):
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
    print("Recorded completed comparisons in the darija-sentiment experiment.")

if __name__ == "__main__":
    main()
