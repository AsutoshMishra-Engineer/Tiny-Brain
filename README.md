# Tiny Brain

A small Transformer language model built from scratch in PyTorch. It runs on a laptop CPU and uses no paid APIs.

Tiny Brain answers in two ways:

1. **Knowledge base.** Every `Human:` / `Tiny Brain:` pair in `data/corpus/*.txt` is searchable. When your question is close to one of them, you get that curated answer in about 20 ms. When nothing is close enough, it replies "I am not sure about that yet" and shows clickable related questions.
2. **Neural model.** The Transformer, trained on the corpus, writes text one character at a time. A model this small (1.8M parameters) produces fluent-looking but usually wrong sentences, so its output is **off by default**. Set `"allow_generated": true` in the API or use `--allow-generated` in the CLI to see it. Generated answers are labelled in the UI.

The easiest way to make Tiny Brain answer more questions is to add more Q&A pairs. Retraining matters much less.

## Quick start (Windows)

```bat
python -m venv venv
venv\Scripts\pip install -r requirements.txt
start_tinybrain.bat
```

The script opens http://localhost:8000. Interactive API docs are at http://localhost:8000/docs.

To chat in the terminal instead:

```bat
venv\Scripts\python.exe -m src.generate
venv\Scripts\python.exe -m src.generate --prompt "What is overfitting?"
```

## Teach it new things

1. Add a `.txt` file to `data/corpus/` (or edit an existing one). Files are named `NN_topic.txt` and loaded in name order:

   ```text
   # Lines starting with # are comments.
   Human: What is the capital of Brazil?
   Tiny Brain: Brasilia is the capital of Brazil.
   ```

   You can write `{params}`, `{layers}`, `{heads}`, `{d_model}` or `{block_size}`, and they are replaced with the real model's numbers.
2. **Restart the server.** The knowledge base reloads at start-up, so new answers work right away with no retraining.
3. **Optionally retrain** so the neural model also learns the new text:

   ```bat
   venv\Scripts\python.exe -m src.train
   ```

   By default training stops after 2,500 steps, 45 minutes, or when validation loss stops improving, whichever comes first. The best weights go to `checkpoints/best_model.pt`, and the vocabulary is stored inside the checkpoint. Run `python -m src.train --help` for all options, for example `--max_minutes 10`.

### Corpus writing rules

- **Format:** one `Human:` line followed directly by one `Tiny Brain:` line, then a blank line. Every other line must be a `#` comment.
- **Questions:** write them the way a student would naturally ask. Put common abbreviations in the question, for example `What is third normal form (3NF)?`, so short searches find it.
- **Answers:** 1 to 3 clear, factual sentences in calm, plain English. Use plain ASCII only, with no emojis.
- **No vendors:** answers must not mention OpenAI, Anthropic, or other AI companies and their products, or external AI APIs.
- **One question, one place:** before adding a question, search `data/corpus/` for it. If two files contain the same question, only the later file's answer is ever shown. Go deeper in a new file instead of repeating a basic definition from an earlier one.
- **Check:** after editing, run `venv\Scripts\python.exe -m pytest -q`.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Model status, parameter count, number of knowledge entries |
| POST | `/generate` | Answer a prompt (JSON) |
| POST | `/stream` | Same answer, streamed as server-sent events |

Request body (only `prompt` is required):

```json
{"prompt": "What is attention?", "max_tokens": 200, "temperature": 0.0, "top_k": null,
 "use_knowledge": true, "allow_generated": false}
```

| Field | Range | Meaning |
|---|---|---|
| `prompt` | 1 to 1000 characters, not blank | Your question |
| `max_tokens` | 1 to 400 | Maximum characters the model may generate |
| `temperature` | 0.0 to 2.0 | 0 gives the most likely answer; higher values give more variety |
| `top_k` | 1 to 100, or null | Sample only from the k most likely characters |
| `use_knowledge` | true or false | Set to false to test the neural model alone |
| `allow_generated` | true or false | When no curated answer matches, return the model's generated text instead of the fallback message |

The response includes `source`, which is `knowledge`, `model`, or `fallback`, along with `matched_question` and `suggestions`. Invalid input returns HTTP 422, and too many requests return 429.

Environment variables (all optional):

| Variable | Default | Meaning |
|---|---|---|
| `CHECKPOINT_PATH`, `VOCAB_PATH`, `CORPUS_DIR` | project files | Override file locations (relative paths start from the project root) |
| `ALLOWED_ORIGINS` | `*` | Comma-separated list of sites allowed to call the API from a browser |
| `RATE_LIMIT_PER_MINUTE` | `60` | Requests allowed per client IP per minute (`0` turns it off) |
| `TRUST_PROXY` | `0` | Set to `1` behind Render or Cloudflare so the real client IP is used |

## Tests

```bat
venv\Scripts\pip install -r requirements-dev.txt
venv\Scripts\python.exe -m pytest -q
```

## Project layout

```
data/corpus/     training text and knowledge base (edit or add files here)
src/tokenizer.py character tokenizer (fixed printable-ASCII vocabulary)
src/model.py     the Transformer
src/train.py     training script
src/knowledge.py knowledge-base search (TF-IDF)
src/inference.py loads the model and answers questions (shared by API, CLI, tests)
src/generate.py  terminal chat
deploy/app.py    FastAPI server, also serves web/
web/             chat UI and Supabase schema
tests/           pytest suite
```

## Who works on what

Two AI agents develop this project in the same folder, so each area has one owner to avoid conflicting edits.

| Area | Owner |
|---|---|
| `data/corpus/`, `web/index.html` styling, `README.md`, `masterplan.md` | Claude (Kiro) |
| `src/` (model, search engine, training), `tests/`, `deploy/`, Git commits and pushes, Render and Cloudflare deployments | Antigravity |

When one agent finishes, it reports which files it changed. The other agent does not edit those files until that work is committed.
