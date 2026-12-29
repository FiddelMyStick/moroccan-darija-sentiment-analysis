# Using the Darija sentiment dashboard

## Analyze a video

1. Open the dashboard address for your running deployment. The default local address is `http://localhost:8501`.
2. Select **YouTube video** and paste a video URL or ID.
3. Choose the maximum number of comments and click **Analyze**.
4. Read the positive and negative percentages and the per-comment predictions.
5. Expand **Compare individual models** to see each model's votes.
6. Use **Download predictions as CSV** to save the report.

Video analysis requires the deployment's YouTube API key to be configured. The app fetches top-level comments, subject to availability and the chosen limit.

## Analyze text directly

1. Select **Comments**.
2. Enter one comment per line and click **Analyze**.

## Understanding the results

The headline percentages use the selected model, currently fine-tuned MARBERT in the 0.3.0 demo. They describe the model's predictions for the fetched comments. They do not measure the model's accuracy or represent all viewers.

Model consensus uses a majority of the individual model votes and can be tied. It can differ from the selected model's prediction. Both are included in the CSV alongside each model's vote.

Latin Darija, sarcasm and short comments can be misclassified. The current production model does not apply the experimental Latin word mapper.
