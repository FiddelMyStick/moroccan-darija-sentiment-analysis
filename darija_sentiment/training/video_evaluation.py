"""Evaluate the baseline on videos held out as complete groups."""

import argparse
import json
from pathlib import Path

from sklearn.model_selection import GroupKFold

from darija_sentiment.baseline import ROOT, make_model, metrics, normalize, read_rows


def grouped_examples(rows):
    groups = {}
    for row in rows:
        video = row.get("video_id")
        comment = row.get("comment")
        label = row.get("label")
        if not isinstance(video, str) or not video or not isinstance(comment, str):
            continue
        text = normalize(comment)
        if text and type(label) is int and label in (0, 1):
            groups.setdefault(text, []).append((video, label))
    # Conflicting labels for the same normalized text are excluded globally.
    return [(text, label, video) for text, entries in groups.items()
            if len({label for _, label in entries}) == 1
            for video, label in sorted(set(entries))]


def evaluate_videos(data_path, folds=5):
    examples = grouped_examples(read_rows(data_path))
    if len({video for _, _, video in examples}) < folds or folds < 2:
        raise ValueError("Need at least two folds and one distinct video per fold")
    texts, labels, videos = zip(*examples)
    all_true, all_predicted, results = [], [], []
    for train_idx, test_idx in GroupKFold(n_splits=folds).split(texts, labels, videos):
        test_texts = {texts[i] for i in test_idx}
        # Identical comments from other videos must not enter the training fold.
        clean_train = [i for i in train_idx if texts[i] not in test_texts]
        y_train = [labels[i] for i in clean_train]
        if len(set(y_train)) != 2:
            raise ValueError("A training fold lacks one of the two labels")
        model = make_model()
        model.fit([texts[i] for i in clean_train], y_train)
        truth = [labels[i] for i in test_idx]
        predicted = model.predict([texts[i] for i in test_idx]).tolist()
        all_true.extend(truth)
        all_predicted.extend(predicted)
        results.append({"test_videos": sorted({videos[i] for i in test_idx}),
                        "train_count": len(clean_train), "test_count": len(truth),
                        "removed_train_overlap": len(train_idx) - len(clean_train),
                        "metrics": metrics(truth, predicted)})
    return {"folds": results, "aggregate": metrics(all_true, all_predicted)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/annotations/legacy_youtube_train.json")
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/tfidf_video_folds.json")
    args = parser.parse_args()
    report = evaluate_videos(args.data, args.folds)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["aggregate"], indent=2))


if __name__ == "__main__":
    main()
