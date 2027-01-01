"""Fine-tune MARBERTv2 on the fixed training split using CUDA."""

import argparse
import json
import math
import random
import time
from pathlib import Path

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

from darija_sentiment.baseline import ROOT
from darija_sentiment.data_tools.dataset import prepare
from darija_sentiment.paths import ENCODER
from darija_sentiment.text import clean_text


def score(truth, predicted):
    return {"accuracy": accuracy_score(truth, predicted),
            "macro_f1": f1_score(truth, predicted, average="macro", zero_division=0),
            "classification_report": classification_report(truth, predicted, labels=[0, 1], output_dict=True,
                                                           zero_division=0),
            "confusion_matrix": confusion_matrix(truth, predicted, labels=[0, 1]).tolist()}


def run(output, epochs=3, batch_size=4, accumulation=4, max_length=96, learning_rate=2e-5):
    import torch
    from torch.utils.data import DataLoader
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable in this environment")
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Experiment output already exists; choose a new folder")
    output.mkdir(parents=True, exist_ok=True)
    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)
    splits, manifest = prepare()
    tokenizer = AutoTokenizer.from_pretrained(str(ENCODER), local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(str(ENCODER), num_labels=2,
                                                                local_files_only=True, use_kernels=False,
                                                                attn_implementation="eager").to("cuda")
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.config.use_cache = False

    def collate(rows):
        inputs = tokenizer([clean_text(r["comment"]) for r in rows], padding=True, truncation=True,
                           max_length=max_length, return_tensors="pt")
        return inputs, torch.tensor([r["label"] for r in rows], dtype=torch.long)

    loaders = {name: DataLoader(rows, batch_size=batch_size, shuffle=name == "train", collate_fn=collate)
               for name, rows in splits.items()}
    counts = np.bincount([r["label"] for r in splits["train"]], minlength=2)
    weights = torch.tensor(len(splits["train"]) / (2 * counts), dtype=torch.float32, device="cuda")
    criterion = torch.nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=0.01, foreach=False)
    total_steps = math.ceil(len(loaders["train"]) / accumulation) * epochs
    warmup = max(1, round(total_steps * 0.1))
    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lambda step: min(
        (step + 1) / warmup, max(0.0, (total_steps - step) / max(total_steps - warmup, 1))))
    scaler = torch.amp.GradScaler("cuda")

    def evaluate(loader, current):
        current.eval()
        truth, predictions = [], []
        with torch.inference_mode():
            for inputs, labels in loader:
                with torch.autocast("cuda", dtype=torch.float16):
                    logits = current(**inputs.to("cuda")).logits
                truth.extend(labels.tolist())
                predictions.extend(logits.argmax(dim=-1).cpu().tolist())
        return score(truth, predictions)

    history, best = [], -1.0
    started = time.monotonic()
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        loss_sum = 0.0
        for step, (inputs, labels) in enumerate(loaders["train"], 1):
            with torch.autocast("cuda", dtype=torch.float16):
                logits = model(**inputs.to("cuda")).logits
                loss = criterion(logits, labels.to("cuda"))
            loss_sum += float(loss.detach())
            scaler.scale(loss / accumulation).backward()
            if step % accumulation == 0 or step == len(loaders["train"]):
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad(set_to_none=True)
                scheduler.step()
            if step % 100 == 0:
                print(f"Epoch {epoch + 1}/{epochs}, batch {step}/{len(loaders['train'])}, "
                      f"elapsed {time.monotonic() - started:.0f}s", flush=True)
        validation = evaluate(loaders["validation"], model)
        history.append({"epoch": epoch + 1, "mean_loss": loss_sum / len(loaders["train"]),
                        "validation": validation})
        print(f"Epoch {epoch + 1} validation macro F1: {validation['macro_f1']:.4f}", flush=True)
        if validation["macro_f1"] > best:
            best = validation["macro_f1"]
            model.save_pretrained(output / "model", safe_serialization=True)
            tokenizer.save_pretrained(output / "model")
        (output / "history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
    del model, optimizer, scheduler, scaler
    torch.cuda.empty_cache()
    best_model = AutoModelForSequenceClassification.from_pretrained(
        str(output / "model"), local_files_only=True, use_kernels=False, attn_implementation="eager").to("cuda")
    result = {"representation": "marbertv2_finetuned", "seed": 42, "epochs": epochs,
              "batch_size": batch_size, "accumulation": accumulation, "max_length": max_length,
              "learning_rate": learning_rate, "selection": "validation macro F1",
              "split_sha256": manifest["split_sha256"], "history": history,
              "validation": evaluate(loaders["validation"], best_model),
              "test_holdout": evaluate(loaders["test_holdout"], best_model),
              "test_msac": evaluate(loaders["test_msac"], best_model),
              "elapsed_seconds": round(time.monotonic() - started, 1)}
    (output / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({name: result[name]["macro_f1"] for name in ("validation", "test_holdout", "test_msac")},
                     indent=2), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/experiments/marbert_finetuned")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--accumulation", type=int, default=4)
    args = parser.parse_args()
    if min(args.epochs, args.batch_size, args.accumulation) < 1:
        parser.error("Epochs, batch size and accumulation must be positive")
    run(args.output, args.epochs, args.batch_size, args.accumulation)

if __name__ == "__main__":
    main()
