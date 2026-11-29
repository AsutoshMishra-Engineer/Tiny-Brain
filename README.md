# Tiny Brain

A small Transformer language model built from scratch in PyTorch. It runs on a laptop CPU and uses no paid APIs.

Tiny Brain answers in two ways:

1. **Knowledge base.** Every `Human:` / `Tiny Brain:` pair in `data/corpus/*.txt` is searchable. When your question is close to one of them, you get that curated answer in about 20 ms. When nothing is close enough, it replies "I am not sure about that yet" and shows clickable related questions.
2. **Neural model.** The Transformer, trained on the corpus, writes text one character at a time. A model this small (1.8M parameters) produces fluent-looking but usually wrong sentences, so its output is **off by default**. Set `"allow_generated": true` in the API or use `--allow-generated` in the CLI to see it. Generated answers are labelled in the UI.

The easiest way to make Tiny Brain answer more questions is to add more Q&A pairs. Retraining matters much less.

## How it works without paid APIs

Every part of Tiny Brain runs on your own machine or on a free server, and no request ever goes to an outside AI service.

```
browser (web/index.html)
   |  POST /generate
   v
FastAPI server (deploy/app.py)        validation, rate limit, CORS
   v
Engine (src/inference.py)
   |-- 1. Knowledge base (src/knowledge.py)   TF-IDF search over data/corpus/*.txt
   |        match found  -> curated answer, source "knowledge"
   |        no match     -> fallback message + related questions, source "fallback"
   |-- 2. Transformer (src/model.py)          only if allow_generated is true, source "model"
```

- **Search:** pure Python TF-IDF with aliases for common abbreviations (for example "ml" and "machine learning"). There are no embedding APIs and no extra libraries. The knowledge base loads in under 0.2 seconds, and a lookup takes about 0.1 ms.
- **Model:** a 1.8M-parameter decoder-only Transformer written and trained from scratch in PyTorch on a laptop CPU. Its weights are stored in `checkpoints/best_model.pt`.
- **Hosting:** the same server runs locally through `start_tinybrain.bat` and in the cloud on Render's free tier. The web page is also served from Cloudflare.

## What Tiny Brain knows

The knowledge base holds **1,002 question-and-answer pairs in 19 topic files**. Each file covers one area, so new topics are added as new files without touching existing ones.

| File | Topic | Pairs |
|---|---|---|
| `01_tiny_brain.txt` | Identity, small talk, how to use and teach Tiny Brain | 37 |
| `02_ai_ml.txt` | AI and machine learning fundamentals, Transformers, LLM concepts | 120 |
| `03_programming.txt` | Python, data structures basics, Git, web, databases, computer basics | 87 |
| `04_math_science.txt` | Math, physics, chemistry, biology, space | 67 |
| `05_general.txt` | Geography, history, study and career advice, health, everyday help | 69 |
| `06_data_structures_algorithms.txt` | Arrays to graphs, sorting, dynamic programming, complexity | 80 |
| `07_operating_systems_dbms_networks.txt` | Operating systems, DBMS, computer networks | 79 |
| `08_deep_learning_pytorch_web.txt` | Deep learning math, PyTorch, web APIs | 43 |
| `09_linux_cybersecurity_system_design.txt` | Linux internals, security, system design | 29 |
| `10_cloud_devops_git_cicd.txt` | AWS, Terraform, Docker, Kubernetes, CI/CD, advanced Git | 55 |
| `11_python_ecosystem_data_engineering.txt` | Python ecosystem, concurrency, data engineering | 20 |
| `12_software_engineering_testing_security.txt` | Design patterns, SOLID, testing, secure development | 57 |
| `13_modern_web_frameworks_fullstack.txt` | React and modern full-stack frameworks | 15 |
| `14_typescript_nodejs_mobile_engineering.txt` | TypeScript, Node.js runtime, React Native, Flutter, API patterns | 57 |
| `15_mlops_vision_audio_ai.txt` | MLOps, computer vision, audio AI | 20 |
| `16_developer_tooling_debugging_linux_cli.txt` | CLI tools, debugging and profiling, Bash | 47 |
| `17_data_analytics_sql_statistics.txt` | Data analytics, SQL, statistics | 20 |
| `18_microservices_distributed_systems_kafka.txt` | Kafka, consensus, distributed data patterns, gRPC, tracing | 50 |
| `19_advanced_ai_nlp_llm_architectures.txt` | Advanced NLP and LLM architectures | 50 |

The test suite checks every file on each run. It rejects bad formatting, non-ASCII text, answers outside 1 to 3 sentences, duplicate questions across files, and vendor names. A recall check at the 1,001 milestone showed that every question, typed exactly or in lowercase without punctuation, returns its own answer (1,001 of 1,001).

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

## Accounts and chat history (web UI)

Guests can chat without signing in. The header has a **Sign In** pill and a history button that opens a drawer of earlier conversations, with **New Chat** at the top. Each conversation is saved in the browser's localStorage, with a separate list per account (or for the guest). Its id is also sent as `session_id`, so follow-up questions keep their context.

The UI expects these endpoints. Until the server provides them, it shows "Accounts are not available on this server yet" and keeps working in guest mode.

| Method | Path | Body | Success response |
|---|---|---|---|
| POST | `/auth/signup` | `{"email", "password"}` | `{"access_token", "user": {"email"}}`, or `{"user", "message"}` when email confirmation is pending |
| POST | `/auth/signin` | `{"email", "password"}` | `{"access_token", "user": {"email"}}` |
| POST | `/auth/signout` | `{"access_token"}` | any 2xx |

Errors should return `{"detail": "message"}`, with 401 for wrong credentials and 429 when rate limited. The token goes in the JSON body, not an `Authorization` header, because the API's CORS policy allows only `Content-Type`. The browser stores only the token and email, never the password.

## Follow-up chips

Under each answer, the web UI shows 2 or 3 clickable follow-up questions, such as "Show in Python" or a closely related topic. They come from `web/related.json`, which lists related knowledge-base questions for every entry, so every chip sends a question Tiny Brain can answer. Rebuild it after changing the corpus:

```bat
venv\Scripts\python.exe scripts\build_related.py
```

When you change `web/format.js` or `web/related.json`, also bump the `?v=` number where `index.html` loads them, so browsers do not keep an old cached copy.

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
