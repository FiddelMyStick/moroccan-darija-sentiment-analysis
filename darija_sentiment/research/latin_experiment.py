"""Evaluate an experimental, limited Latin Darija word mapping on CPU.

The mapping is opt-in and leaves unknown words unchanged. It is not a general
transliterator. The production prediction path does not use it.
"""

import argparse
import json
import re
from pathlib import Path

from darija_sentiment.baseline import ROOT
from darija_sentiment.research.variation_check import examples

WORDS = {
    "zwin": "زوين", "zwina": "زوينة", "bzaf": "بزاف", "khayb": "خايب",
    "khayba": "خايبة", "3jbni": "عجبني", "3jbniw": "عجبني", "char7": "شرح",
    "dyalk": "ديالك", "machi": "ماشي", "mzyan": "مزيان", "mzyana": "مزيانة",
    "khedma": "خدمة", "n9iya": "نقية", "tstahel": "تستاهل", "dda3m": "الدعم",
    "ssout": "الصوت", "wade7ch": "واضحش", "chokran": "شكرا", "3la": "على",
    "lmajhoud": "المجهود", "nihaiyan": "نهائيا", "lvideo": "الفيديو",
    "hada": "هذا", "had": "هاد", "mrahba": "مرحبا", "3lach": "علاش",
    "b7al": "بحال", "safi": "صافي", "mli7": "مليح", "3yane": "عيان",
    "za3ma": "زعما", "zwinin": "زوينين", "w": "و", "ma": "ما", "ch": "ش",
}
SIGNALS = frozenset(WORDS) - {"had", "hada", "w", "ma", "ch", "safi"}
WORD = re.compile(r"[A-Za-z0-9]+")


def normalize_latin(text):
    words = WORD.findall(text)
    # Require two distinct Darija signals to reduce accidental conversion of English.
    if len({w.lower() for w in words} & SIGNALS) < 2:
        return text
    return WORD.sub(lambda m: WORDS.get(m.group().lower(), m.group()), text)


def compare(rows, predict):
    originals = [r["text"] for r in rows]
    mapped = [normalize_latin(t) for t in originals]
    before = [int(v) for v in predict(originals)]
    after = [int(v) for v in predict(mapped)]
    results = [{**r, "mapped": m, "before": a, "after": b}
               for r, m, a, b in zip(rows, mapped, before, after)]
    return {"scope": "Illustrative smoke test using a small hand-written dictionary; no independent benchmark.",
            "count": len(rows), "changed_texts": sum(a != b for a, b in zip(originals, mapped)),
            "correct_before": sum(r["before"] == r["label"] for r in results),
            "correct_after": sum(r["after"] == r["label"] for r in results), "examples": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/latin_experiment.json")
    args = parser.parse_args()
    from darija_sentiment.representations import FineTunedEncoder

    model = FineTunedEncoder(ROOT / "artifacts/experiments/marbert_finetuned/model", device="cpu")
    rows = [r for r in examples() if r["variant"] == "latin"]
    report = compare(rows, lambda texts: model.transform(texts).argmax(axis=1))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "examples"}, indent=2))


if __name__ == "__main__":
    main()
