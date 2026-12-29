# Final acceptance notes

## Verified workflow

| Capability | Evidence |
|---|---|
| YouTube URL to comments and predictions | User ran Ubuntu 0.3.0 against a live video and received 20 predictions |
| Shared text preprocessing and model inference | API health reported models loaded; live response selected `marbert_finetuned/head` |
| Video sentiment percentages | Dashboard reported 45% positive and 55% negative |
| Per-comment and model comparisons | Export contained selected predictions, consensus and ten model columns |
| CSV export | Supplied CSV contained 20 rows, with 9 positive and 11 negative selected predictions |
| Automated checks | 27 local unit tests and Ruff passed; offline video flow and simulated dashboard interaction passed |
| Portable packaging | 0.3.0 and 0.3.1 archives passed checksum and ZIP integrity checks |

The 0.3.0 dashboard needed `PYTHONPATH: /app` in its Compose environment. The 0.3.1 Dockerfile includes the path directly. Ubuntu validation of 0.3.1 remains pending.

## Model evidence and limitations

See `reports/finetune_comparison.md` for the held-out evaluation and diagnostics. Fine-tuned MARBERT achieved video-group validation macro F1 of 0.7428 in one run. The live video's predictions have no independent labels, so its percentages cannot establish accuracy.

The example CSV had 5 positive and 15 negative consensus votes, compared with 9 positive and 11 negative selected-model predictions. The dashboard labels these separately.

Latin Darija support remains limited. External candidate data is staged separately because dialect and political-stance labels may not match the target sentiment task.

## Remaining delivery work

- Review the final report, project diagrams and demonstration material for the course submission.
- Confirm the corrected 0.3.1 image on Ubuntu when convenient.
- Automated image publishing remains incomplete. Current releases are versioned ZIP packages built on the target machine.
