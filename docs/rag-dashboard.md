# Optional RAG dashboard

The 0.5.0 feature branch adds an opt-in theme summary to the existing prediction flow. The classifier still calculates all percentages. The summary retrieves up to four representative comments from each predicted class and asks the configured local chat model for themes with evidence IDs.

## Configuration

Set `LLM_BASE_URL` to the chat server's origin, without `/v1`, and `LLM_MODEL` to its reported model alias. The API process must be able to reach that origin. The dashboard checkbox is off by default. If configuration or generation fails, predictions remain available.

The reported Elucidator server uses the alias `local-model`. Its `127.0.0.1:8080` address refers to Elucidator itself. A process on another machine needs an address reachable from that process. No remote-access setup is included in this branch.

## Validation

Automated tests cover retrieval, evidence references, the API response and the unconfigured fallback using a fake chat response. Review generated themes against their cited comments. Centroid retrieval can miss less common themes and valid IDs do not guarantee accurate summaries.

A two-comment Qwen smoke test returned generic themes. A subsequent four-comment test produced specific, supported themes. Checks on a real 20-comment export produced valid IDs but grouped unrelated evidence. The latest run requested English and returned English themes. C002 and C004 were reasonably grouped as praise, C001, C006 and C008 were broadly supported, but C007 was incorrectly described as appreciation despite criticizing local schools and network service. C005 was assigned a corruption theme that does not fit its main historical and ethnic-identity argument. Output-language control works in this sample; semantic grounding remains unreliable. Live dashboard generation remains unverified.

## Release boundary

Keep the validated 0.4.0 best-model VM demo available. Merge this branch after the live model check and dashboard demonstration pass. The final VM deployment and remote-access check come afterward.
