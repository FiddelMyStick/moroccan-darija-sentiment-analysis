# Prediction service contract

The Streamlit dashboard calls the FastAPI service. Other applications can use the same prediction endpoint. The running API exposes its generated OpenAPI documentation at `/docs` and its schema at `/openapi.json`.

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /health` | Service status and whether the model registry is loaded |
| `GET /stats` | Process-local request count, status counts, server errors and mean request latency |
| `POST /v1/predict` | Predict from comments or fetch a YouTube video's available top-level comments |

Provide exactly one of `comments` or `video`. Comment batches and video limits are capped at 500. The video limit defaults to 100. Video requests use the server's `YOUTUBE_API_KEY` by default. A caller can override it for one request with the `X-YouTube-API-Key` header. The override is not stored in prediction logs. Treat it as a secret and send requests over a trusted network or HTTPS.

Example direct-text request

```json
{"comments":["هاد الشرح زوين بزاف","الصوت خايب وما واضحش"]}
```

Example video request

```json
{"video":"https://youtu.be/CWecwbiF-3Y","limit":20}
```

## Response

The response contains `selected_model`, `selected_summary`, `summary` and `predictions`. Each prediction includes the original `comment`, numeric `label` (1 positive, 0 negative), `consensus` (1, 0 or null for a tie) and `models` with individual votes. The selected summary counts the chosen model's predictions. The other summary counts consensus votes. Both include the count and positive/negative/tied totals. Consult `darija_sentiment/presentation.py` for the exact percentage convention.

Set `generate_summary` to true to request optional themes. `theme_language` accepts `en` or `fr` and defaults to `en`. The response may include `generated_summary` with themes and evidence, or `summary_error` when generation is unavailable. Predictions remain available. Theme language is requested from the LLM and is not guaranteed. Citations require human review.

Invalid or empty requests return 422. Video requests can return 503 when the YouTube key is missing and 502 when fetching fails. Results describe the available sampled comments and do not measure all viewers' opinions.

## Access and runtime configuration

Set `API_BEARER_TOKEN` on the API and dashboard services to protect `/v1/predict` and `/stats` with `Authorization: Bearer <token>`. `/health` remains public for container health checks. The dashboard reads the same token from its server environment; it is not sent to the browser. If no token is configured, these endpoints are unauthenticated and should only be reachable on a trusted private network. The dashboard's optional password field sends a caller-provided YouTube key as `X-YouTube-API-Key` for that request. The server uses its own key when the override is blank.

The optional LLM request timeout is controlled by `LLM_TIMEOUT_SECONDS` (1–300 seconds; default 45). This bounds each theme-generation request. It does not affect sentiment prediction.

## Scope

The current release is a locally validated demonstration. Public service readiness requires HTTPS, access controls, request-rate and size limits, and operational monitoring. The service does not implement user accounts or persistent user sessions. A bearer token is shared service access, not per-user identity or quota management.
