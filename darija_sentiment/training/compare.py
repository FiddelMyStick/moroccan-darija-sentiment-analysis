"""Write a readable comparison of completed training runs."""

import json

from darija_sentiment.baseline import ROOT
from darija_sentiment.paths import MODELS


def main():
    rows = []
    for representation in ("tfidf", "word2vec", "marbert"):
        path = MODELS / representation / "metrics.json"
        if not path.exists():
            continue
        result = json.loads(path.read_text(encoding="utf-8"))
        for classifier, splits in result["classifiers"].items():
            row = {"model": f"{representation}/{classifier}"}
            for split, score in splits.items():
                report = score["classification_report"]
                row[split + "_macro_f1"] = report["macro avg"]["f1-score"]
                row[split + "_accuracy"] = report["accuracy"]
            rows.append(row)
    rows.sort(key=lambda row: row["validation_macro_f1"], reverse=True)
    folder = ROOT / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "model_comparison.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    lines = ["# Model comparison", "", "Ranked by video-group validation macro F1.", "",
             "| Model | Validation F1 | Annotator holdout F1 | MSAC F1 |", "|---|---:|---:|---:|"]
    for row in rows:
        lines.append(f"| {row['model']} | {row['validation_macro_f1']:.3f} | {row['test_holdout_macro_f1']:.3f} | {row['test_msac_macro_f1']:.3f} |")
    (folder / "model_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    chart = ['<svg xmlns="http://www.w3.org/2000/svg" width="850" height="' + str(65 + 35 * len(rows)) + '">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<text x="15" y="24" font-family="sans-serif" font-size="17">Validation macro F1</text>']
    for index, row in enumerate(rows):
        y = 42 + index * 35
        width = round(500 * row["validation_macro_f1"])
        chart.extend([f'<text x="15" y="{y + 17}" font-family="sans-serif" font-size="13">{row["model"]}</text>',
                      f'<rect x="230" y="{y}" width="{width}" height="22" fill="#3178a7"/>',
                      f'<text x="{240 + width}" y="{y + 17}" font-family="sans-serif" font-size="13">{row["validation_macro_f1"]:.3f}</text>'])
    chart.append("</svg>")
    (folder / "model_comparison.svg").write_text("\n".join(chart), encoding="utf-8")
    if rows:
        representation, classifier = rows[0]["model"].split("/")
        result = json.loads((MODELS / representation / "metrics.json").read_text(encoding="utf-8"))
        matrices = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="270">',
                    '<rect width="100%" height="100%" fill="white"/>',
                    f'<text x="15" y="22" font-family="sans-serif" font-size="16">{rows[0]["model"]} confusion matrices</text>']
        for index, split in enumerate(("validation", "test_holdout", "test_msac")):
            x = 15 + index * 255
            matrix = result["classifiers"][classifier][split]["confusion_matrix"]
            matrices.append(f'<text x="{x}" y="50" font-family="sans-serif" font-size="14">{split}</text>')
            for actual in range(2):
                for predicted in range(2):
                    cx, cy = x + predicted * 105, 65 + actual * 90
                    count = matrix[actual][predicted]
                    color = "#cce5f5" if actual == predicted else "#f7dbca"
                    matrices.extend([f'<rect x="{cx}" y="{cy}" width="100" height="85" fill="{color}"/>',
                                     f'<text x="{cx + 12}" y="{cy + 32}" font-family="sans-serif" font-size="16">{count}</text>',
                                     f'<text x="{cx + 8}" y="{cy + 55}" font-family="sans-serif" font-size="11">actual {actual}, predicted {predicted}</text>'])
        matrices.append("</svg>")
        (folder / "confusion_matrices.svg").write_text("\n".join(matrices), encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
