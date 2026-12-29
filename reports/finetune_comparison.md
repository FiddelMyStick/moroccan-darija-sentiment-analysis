# MARBERTv2 fine-tuning experiment

The experiment fine-tuned the encoder and classification head on the existing training split using the GTX 1660 Ti. The checkpoint was selected using video-group validation macro F1. The annotator holdout and MSAC were evaluated after selection.

| Macro F1 | Frozen MARBERT + logistic | Fine-tuned MARBERT |
|---|---:|---:|
| Video-group validation | 0.7298 | 0.7428 |
| Annotator holdout | 0.6612 | 0.6797 |
| MSAC holdout | 0.9188 | 0.9136 |

Validation F1 by epoch was 0.7428, 0.7403 and 0.7325. Epoch 1 was retained. The run took about 15 minutes.

The improvement is from one training run. Held-out annotator comments can share videos with training, and the MSAC split comes from a corpus partly used for training. Short example phrases can still be misclassified.

The checkpoint and full metrics are in `artifacts/experiments/marbert_finetuned/`. The existing `0.1.0` Docker release remains unchanged.

## Validation diagnostics

On 1,085 validation comments, the fine-tuned model corrected 72 frozen-model errors and introduced 57 new errors. Short-comment macro F1 rose from 0.713 to 0.749, and negation-slice F1 rose from 0.600 to 0.630. Emoji-slice F1 fell from 0.747 to 0.724. Slice sizes are small and the negation and emoji rules are approximate.

With four CPU threads on Legion, mean single-comment time was 78.6 ms for frozen MARBERT and 64.8 ms for fine-tuned MARBERT. A 32-comment batch took 3.28 s and 2.56 s respectively. These are single local benchmark runs, not guaranteed latency figures.

Full results are in `reports/validation_diagnostics.json`. The `0.2.0` candidate adds the fine-tuned checkpoint as a tenth model and selects it by validation F1. The image requires additional memory and storage because both transformer checkpoints are retained.
