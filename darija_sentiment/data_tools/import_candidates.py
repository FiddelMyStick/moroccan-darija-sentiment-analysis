"""Stage external labeled files for review without changing training splits."""

import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from darija_sentiment.baseline import ROOT
from darija_sentiment.data_tools.dataset import prepare, text_key
from darija_sentiment.text import clean_text

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
LABELS = {"positive": 1, "pos": 1, "p": 1, "negative": 0, "neg": 0, "n": 0}
SOURCES = (("new1.csv", "Feed", "Sentiment", "ID"), ("new2.csv", "text", "class", "id"),
           ("ElecMorocco2016.xlsx", "comment_message", "sentiment", "index"))


def excel_rows(path):
    """Read the first worksheet of the supplied single-sheet workbook."""
    def tag(name):
        return f"{{{NS}}}{name}"
    with zipfile.ZipFile(path) as archive:
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            strings = ["".join(t.text or "" for t in item.iter(tag("t"))) for item in root]
        with archive.open("xl/worksheets/sheet1.xml") as stream:
            header = None
            for _, row in ET.iterparse(stream, events=("end",)):
                if row.tag != tag("row"):
                    continue
                cells = {}
                for cell in row:
                    column = re.match(r"[A-Z]+", cell.get("r", ""))
                    value = cell.find(tag("v"))
                    val = value.text if value is not None else ""
                    if cell.get("t") == "s" and val:
                        val = strings[int(val)]
                    elif cell.get("t") == "inlineStr":
                        val = "".join(t.text or "" for t in cell.iter(tag("t")))
                    if column:
                        cells[column.group()] = val
                if header is None:
                    header = cells
                else:
                    yield {name: cells.get(col, "") for col, name in header.items()}
                row.clear()


def source_rows(path):
    if path.suffix == ".xlsx":
        yield from excel_rows(path)
    else:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield from csv.DictReader(stream)


def script_type(text):
    arabic = bool(re.search(r"[\u0600-\u06ff]", text))
    latin = bool(re.search(r"[A-Za-z]", text))
    return "mixed" if arabic and latin else "arabic" if arabic else "latin" if latin else "other"


def stage(data_dir, output, report_path):
    splits, _ = prepare()
    existing = {r["text_key"] for rows in splits.values() for r in rows}
    counts = {}
    candidates = defaultdict(list)
    for filename, text_col, label_col, id_col in SOURCES:
        stats = Counter()
        labels, scripts = Counter(), Counter()
        for row in source_rows(data_dir / filename):
            stats["rows"] += 1
            text = (row.get(text_col) or "").strip()
            raw_label = (row.get(label_col) or "").strip()
            labels[raw_label] += 1
            label = LABELS.get(raw_label.casefold())
            if label is None or not clean_text(text):
                stats["invalid"] += 1
                continue
            script = script_type(text)
            scripts[script] += 1
            key = text_key(text)
            if key in existing:
                stats["overlap_existing"] += 1
                continue
            candidates[key].append({"comment": text, "label": label, "source": filename,
                                    "source_id": str(row.get(id_col, "")), "script": script})
        counts[filename] = {**stats, "labels": dict(labels), "scripts": dict(scripts)}
    kept = []
    for rows in candidates.values():
        if len({r["label"] for r in rows}) > 1:
            for r in rows:
                counts[r["source"]]["conflicting_duplicate_rows"] = counts[r["source"]].get("conflicting_duplicate_rows", 0) + 1
            continue
        kept.append(rows[0])
        for r in rows[1:]:
            counts[r["source"]]["duplicate_rows"] = counts[r["source"]].get("duplicate_rows", 0) + 1
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as stream:
        for row in kept:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    report = {"sources": counts, "staged_rows": len(kept),
              "note": "Candidates only. Labels may describe political stance or another dialect. No training splits changed."}
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "data/staging/external_candidates.jsonl")
    parser.add_argument("--report", type=Path, default=ROOT / "reports/external_data_audit.json")
    args = parser.parse_args()
    print(json.dumps(stage(args.data, args.output, args.report), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
