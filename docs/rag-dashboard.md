# Optional RAG dashboard

The 0.5.0 feature branch adds an opt-in theme summary to the existing prediction flow. The classifier still calculates all sentiment labels and percentages. The summary retrieves up to four representative comments from each predicted class and asks the configured local chat model for themes with evidence IDs. Comments can be Moroccan Darija in Arabic or Latin script; the current theme-language choices are English and French. They control generated theme text only, not comment language or classifier output.

## Configuration

Set `LLM_BASE_URL` to the chat server's origin, without `/v1`, and `LLM_MODEL` to its reported model alias. The API process must be able to reach that origin. The dashboard checkbox is off by default. If configuration or generation fails, predictions remain available.

The reported Elucidator server uses the alias `local-model`. It listens on `192.168.1.201:8080`, with the Windows Firewall rule restricted to the Ubuntu VM address `192.168.1.26`. The API container reached `/v1/models` in 3 ms and a tiny chat completion in 60 ms in the reported test. llama.cpp is not a Windows service and must be started again after an Elucidator reboot. Keep the unauthenticated LLM endpoint restricted to the VM.

## Validation

Automated tests cover retrieval, evidence references, the API response and the unconfigured fallback using a fake chat response. Review generated themes against their cited comments. Centroid retrieval can miss less common themes and valid IDs do not guarantee accurate summaries.

Live CLI and integrated API/dashboard checks ran against Elucidator's Qwen2.5-7B-Instruct Q4 model using an export sample. A prompt update removed per-comment predicted-label fields, framed comment text as untrusted input and asked the model to omit evidence whose text conflicts with its predicted-class candidate group. In English, the API represented 5 of 8 retrieved IDs; in French, it represented 4 of 8. Returned themes had valid citations and were manually judged supported for this sample, with C005's French theme noted as an oversimplification. C007 and C010, which were predicted Positive despite complaint-like text, and C008 in Latin Darija were omitted. Earlier prompt runs had invalid evidence references. These are small, variable live checks, not an accuracy estimate or proof of general grounding.

The integrated API and dashboard checks verified that summaries are optional, English and French can be requested, and prediction results remain available when the LLM is unreachable. Dashboard text input is one comment per line; pasting a comment containing embedded newlines splits it into multiple inputs. In the reported dashboard check, 10 source comments became 14 lines, so its theme coverage is not directly comparable to the API run on the preserved 10-comment JSON payload. The YouTube backend path preserves fetched comment strings. Keep RAG experimental and disclose the coverage and language limitations.

## Release boundary

Keep the validated 0.4.0 best-model VM demo available. The optional RAG UI is integrated and has passed a limited live API/dashboard check. The 0.5.1 image contains the reviewed prompt update and is running on the VM beside the old demos. Its health check passes. The VM still needs a host-local YouTube API key for video fetching and a reachable LLM endpoint for live RAG. Do not claim RAG is fully validated.
