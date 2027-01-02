# Dashboard guide

## Who does what

The demo operator runs the Docker services on Archer. Elucidator runs the optional Qwen theme model. Visitors open the operator-provided dashboard address in their browser or use the prediction API from their own application. Visitors do not need to install the model or run Docker.

The operator can provide a default YouTube key for video retrieval. The dashboard also offers an optional per-request YouTube key field. Direct text prediction needs no YouTube key. Optional themes depend on the separate Qwen service.

For API integration, the running service exposes its request examples and schema at `/docs`. The source repository contains the detailed response description in `docs/service-contract.md`. The operator is responsible for providing the applicable service access arrangements.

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
