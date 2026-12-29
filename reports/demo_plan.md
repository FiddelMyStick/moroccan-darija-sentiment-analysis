# Final demonstration plan

## Before the demo

1. Use the working Ubuntu 0.3.0 demo or validate 0.3.1 first using `RELEASE.md`.
2. Open the dashboard and confirm the chosen video has available comments.
3. Keep the previously exported CSV as a fallback if YouTube is unavailable.
4. Have `reports/report_support.md` and `reports/finetune_comparison.md` open.

## Five-minute walkthrough

1. **Objective** — Explain the URL-to-sentiment workflow and the Moroccan Darija focus.
2. **Live analysis** — Paste a YouTube URL, choose 20 comments and click **Analyze**. Show the selected model and percentages.
3. **Detailed results** — Show the per-comment labels and expand **Compare individual models**. Explain why consensus can differ.
4. **Export** — Download the CSV and show its selected prediction, consensus and model columns.
5. **Evaluation** — Open **Model metrics**. Compare the frozen and fine-tuned MARBERT validation scores and mention the held-out limitations.
6. **Architecture** — Show the diagram in `reports/report_support.md` and explain the API, dashboard and model artifacts.

If live fetching fails, show the existing CSV and explain the interruption. Do not present a saved result as a live request.

## Expected boundaries

The percentage depends on the fetched comments and may change. Latin Darija remains a limitation. The demo measures application behavior and does not establish the accuracy of individual predictions.
