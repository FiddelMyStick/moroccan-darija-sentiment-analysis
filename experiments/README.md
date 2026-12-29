# Optional video-summary experiment

This prototype takes a dashboard CSV, retrieves representative comments from each predicted sentiment class and asks a local llama.cpp chat model for themes with comment IDs. It stays outside the validated Docker release and does not change the classifier or percentages.

## Run retrieval locally

From the project root on Legion

```powershell
.\.venv\Scripts\python.exe -m experiments.rag_summary --csv "path/to/darija_predictions.csv" --dry-run --output reports/rag_preview.json
```

The output lists selected evidence with IDs. Retrieval uses character TF-IDF similarity to each predicted class centroid. It can miss minority themes.

## Run generation

Once your llama.cpp server is available, provide its origin and reported model name

```powershell
.\.venv\Scripts\python.exe -m experiments.rag_summary --csv "path/to/darija_predictions.csv" --base-url "http://YOUR_SERVER:PORT" --model "YOUR_MODEL_NAME" --output reports/rag_summary.json
```

The prototype sends the selected comments to the specified server. It expects an OpenAI-compatible chat completions endpoint with JSON output support. It checks that cited IDs belong to the matching predicted class. This does not verify that the themes accurately describe the cited comments.

The tower's documented models include Qwen2.5-3B-Instruct, Qwen2.5-7B-Instruct and Qwen3-14B. Start with the 3B or 7B instruct model if available. Live server compatibility and response quality still need testing. The generated themes are suggestions and the classifier remains responsible for numeric percentages.
