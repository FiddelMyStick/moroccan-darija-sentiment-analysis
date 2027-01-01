# Dashboard guide

## Analyze a video

1. Open the dashboard address for your deployment.
2. Select **YouTube video** and enter a public video URL or ID.
3. Choose the comment limit. Leave the optional YouTube key field blank to use the server's configured key.
4. Optionally enable **Generate optional LLM theme summary** and choose English or French.
5. Click **Analyze**. Review the selected model's percentages, individual predictions and model consensus.
6. Download the predictions as CSV.

## Analyze text

Select **Comments** and enter one comment per line. The API accepts multiline comments as individual JSON strings.

## Read the results

Percentages describe the selected model's predictions for the fetched comments. They do not measure accuracy or represent every viewer. Consensus can differ from the selected model and can tie.

The optional theme summary cites selected comments. Expand **Summary evidence** to inspect the cited text. Themes can omit comments or misinterpret dialect, sarcasm and mixed language. Predictions remain available if generation fails.
