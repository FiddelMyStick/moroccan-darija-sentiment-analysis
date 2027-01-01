"""Prepare reproducible, provenance-aware splits from canonical annotations."""

import hashlib
import json
from collections import Counter, defaultdict

from sklearn.model_selection import GroupShuffleSplit, train_test_split

from darija_sentiment.baseline import ROOT, read_rows
from darija_sentiment.text import clean_text

ANNOTATIONS = ROOT / "data/annotations"
NAMES = ("annotator_01", "annotator_02", "annotator_03", "annotator_04")
HOLDOUT_ANNOTATOR = NAMES[0]


def text_key(text):
    return hashlib.sha256(clean_text(text).casefold().encode("utf-8")).hexdigest()


def prepare(folder=ANNOTATIONS):
    candidates = []
    for name in NAMES:
        for row in read_rows(folder / (name + ".json")):
            candidates.append({**row, "source": "youtube_new", "annotator": name})
    for file in ("legacy_youtube_train.json", "legacy_youtube_test.json"):
        for i, row in enumerate(read_rows(folder / file)):
            candidates.append({**row, "id": f"{file}:{i}", "source": "youtube_legacy", "annotator": None})
    candidates.extend(read_rows(folder / "msac.json"))
    groups, invalid = defaultdict(list), 0
    for row in candidates:
        label, text = row.get("label"), row.get("comment")
        if type(label) is not int or label not in (0, 1) or not isinstance(text, str) or not clean_text(text):
            invalid += 1
            continue
        key = text_key(text)
        groups[key].append({"id": str(row.get("id", key)), "text_key": key,
                            "comment": text, "label": label, "source": row["source"],
                            "annotator": row.get("annotator"), "video_id": row.get("video_id")})
    unique, conflicts = [], 0
    for rows in groups.values():
        if len({r["label"] for r in rows}) != 1:
            conflicts += 1
            continue
        # Reserve the holdout annotator's examples when another source repeats them.
        unique.append(next((r for r in rows if r["annotator"] == HOLDOUT_ANNOTATOR), rows[0]))
    holdout = [r for r in unique if r["annotator"] == HOLDOUT_ANNOTATOR]
    msac = [r for r in unique if r["source"] == "msac"]
    youtube = [r for r in unique if r["source"] != "msac" and r["annotator"] != HOLDOUT_ANNOTATOR]
    groups_youtube = [r["video_id"] or r["text_key"] for r in youtube]
    train_idx, val_idx = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(
        youtube, groups=groups_youtube))
    msac_train, msac_test = train_test_split(msac, test_size=0.2, random_state=42,
                                           stratify=[r["label"] for r in msac])
    splits = {"train": [youtube[i] for i in train_idx] + msac_train,
              "validation": [youtube[i] for i in val_idx], "test_holdout": holdout, "test_msac": msac_test}
    video_train = {r["video_id"] for r in splits["train"] if r["video_id"]}
    video_holdout = {r["video_id"] for r in holdout if r["video_id"]}
    manifest = {"seed": 42, "input_rows": len(candidates), "invalid_or_unlabeled": invalid,
                "conflicting_text_groups_excluded": conflicts, "unique_rows": len(unique),
                "splits": {name: {"rows": len(rows), "labels": dict(Counter(r["label"] for r in rows)),
                                  "sources": dict(Counter(r["source"] for r in rows))}
                           for name, rows in splits.items()},
                "holdout_videos_also_in_train": len(video_train & video_holdout),
                "split_sha256": {name: hashlib.sha256("\n".join(sorted(r["text_key"] for r in rows)).encode()).hexdigest()
                                 for name, rows in splits.items()}}
    return splits, manifest


def main():
    _, manifest = prepare()
    output = ROOT / "reports/dataset_manifest.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
