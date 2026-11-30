# Tiny Brain 2.0

A lightweight, autonomous language engine and personal AI assistant built from scratch in PyTorch. It runs on standard hardware with **zero external or paid AI APIs** ($0.00 operating cost).

- **Live Web App (Cloudflare Workers)**: [https://tiny-brain.working-ai.workers.dev](https://tiny-brain.working-ai.workers.dev)
- **Live Backend API (Render Free Tier)**: [https://tiny-brain-fwy3.onrender.com](https://tiny-brain-fwy3.onrender.com)
- **Quality Status**: 225/225 tests passing (100% green).

---

## Architecture

Tiny Brain combines three complementary components to answer questions accurately and instantly:

```
[ Web Browser Client ]                       [ Terminal CLI ]
  web/index.html                               src/generate.py
        |                                             |
        v (POST /generate or /stream)                 |
[ FastAPI Backend: deploy/app.py ]                    |
        |                                             |
        +----------------------+----------------------+
                               |
                               v
                     [ Engine: src/inference.py ]
                               |
         +---------------------+---------------------+
         |                                           |
         v                                           v
[ 1. Knowledge Base ]                       [ 2. Universal Synthesizer ]
  src/knowledge.py                            src/synthesizer.py
  - Pure Python TF-IDF search                 - Multi-language code synthesis
  - Typo resilience & token normalization     - Standardized Intuition & Complexity
  - 2,472 verified pairs in 33 files          - 35+ algorithms across 8 languages
         |                                           |
         +---------------------+---------------------+
                               |
                        (No match fallback)
                               v
                    [ 3. Neural Model ]
                      src/model.py (checkpoints/best_model.pt)
                      - 1.82M parameter causal decoder Transformer
                      - Character-level autoregressive generation
```

1. **Knowledge Base (`src/knowledge.py`)**: Instant lookup (~0.1 ms) over 2,472 curated domain questions and answers across 33 domain files in `data/corpus/`.
2. **Universal Code Synthesizer (`src/synthesizer.py`)**: Dispatches complete, runnable code solutions across Python, JavaScript, TypeScript, Java, C++, C, Go, Rust, and SQL formatted with:
   - `Intuition & Approach`
   - `Time & Space Complexity`
   - `Runnable Code Block` with copy button
   - `Example Walkthrough`
3. **Neural Transformer (`src/model.py`)**: 1.82M-parameter causal decoder Transformer written and trained from scratch in PyTorch. Off by default for deterministic accuracy; enabled with `--allow-generated` or `"allow_generated": true`.

---

## Web UI Features

- **Voice Dictation (Speech-to-Text)**: Click the microphone button to dictate questions using browser-native SpeechRecognition ($0 cost).
- **Voice Read-Aloud (Text-to-Speech)**: Click the "Speak" button on any assistant message to listen via native SpeechSynthesis.
- **Copy Code & Syntax Highlighting**: Every code block features a single-click copy button and language-aware syntax highlighting.
- **No Suggested Prompts**: Answers show only the answer. Type follow-ups such as "simplify", "explain simpler", "step by step" or "convert to Java" yourself; no suggestion chips or "Related topics" lists are shown.
- **Light & Dark Theme**: Toggle between calm editorial light mode and dark mode with persistent user preference.
- **Chat Drawer & Markdown Export**: Save conversation sessions locally and export entire chat transcripts as formatted Markdown (`.md`).

---

## Knowledge Base Scope (2,472 Verified Pairs)

The knowledge base holds **2,472 verified question-and-answer pairs** across 33 modular files in `data/corpus/`:

| File | Topic | Pairs |
|---|---|---|
| `01_tiny_brain.txt` | Identity, small talk, how to use and teach Tiny Brain | 37 |
| `02_ai_ml.txt` | AI and machine learning fundamentals, Transformers, LLM concepts | 120 |
| `03_programming.txt` | Python, data structures basics, Git, web, databases | 87 |
| `04_math_science.txt` | Math, physics, chemistry, biology, space | 67 |
| `05_general.txt` | Geography, history, study and career advice, health | 69 |
| `06_data_structures_algorithms.txt` | Arrays to graphs, sorting, dynamic programming, complexity | 80 |
| `07_operating_systems_dbms_networks.txt` | Operating systems, DBMS, computer networks | 79 |
| `08_deep_learning_pytorch_web.txt` | Deep learning math, PyTorch, web APIs | 43 |
| `09_linux_cybersecurity_system_design.txt` | Linux internals, security, system design | 29 |
| `10_cloud_devops_git_cicd.txt` | AWS, Terraform, Docker, Kubernetes, CI/CD, advanced Git | 55 |
| `11_python_ecosystem_data_engineering.txt` | Python ecosystem, concurrency, data engineering | 20 |
| `12_software_engineering_testing_security.txt` | Design patterns, SOLID, testing, secure development | 57 |
| `13_modern_web_frameworks_fullstack.txt` | React and modern full-stack frameworks | 15 |
| `14_typescript_nodejs_mobile_engineering.txt` | TypeScript, Node.js runtime, React Native, Flutter | 57 |
| `15_mlops_vision_audio_ai.txt` | MLOps, computer vision, audio AI | 20 |
| `16_developer_tooling_debugging_linux_cli.txt` | CLI tools, debugging and profiling, Bash | 47 |
| `17_data_analytics_sql_statistics.txt` | Data analytics, SQL, statistics | 20 |
| `18_microservices_distributed_systems_kafka.txt` | Kafka, consensus, distributed data patterns, gRPC, tracing | 50 |
| `19_advanced_ai_nlp_llm_architectures.txt` | Advanced NLP and LLM architectures | 50 |
| `20_conversational_persona_human_dialogue.txt` | Conversational dialogue, empathetic engineering mentorship | 100 |
| `21_algorithms_leetcode_patterns.txt` | Two pointers, sliding window, fast/slow pointers, intervals | 100 |
| `22_web_apis_databases_security.txt` | REST, GraphQL, gRPC, indexing, Redis, caching, OAuth2 | 100 |
| `23_computer_architecture_hardware.txt` | CPU caching, pipelining, branch prediction, virtual memory | 100 |
| `24_code_snippets_algorithms_multilanguage.txt` | Algorithmic code snippets in Python, JS, C++, Go, Java | 100 |
| `25_multilanguage_code_templates.txt` | Multi-language templates and idiomatic patterns | 100 |
| `26_conversational_software_engineering.txt` | Code reviews, architecture decisions, refactoring advice | 100 |
| `27_system_design_scalability.txt` | Scalability, load balancing, sharding, distributed caches | 150 |
| `28_behavioral_interview_engineering.txt` | Behavioral interview questions, STAR method, trade-offs | 150 |
| `29_advanced_dsa_leetcode_patterns.txt` | 0/1 Knapsack, Coin Change, LIS, LCS, Trapping Rain Water, DSU | 101 |
| `30_concurrency_multithreading_async.txt` | Goroutines, WaitGroups, Mutex, Promise.all, Arc/Mutex | 95 |
| `31_concurrency_systems_sql_snippets.txt` | CTEs, window functions, WAL, consistent hashing, rate limiting | 100 |
| `32_fullstack_web_apis_sql.txt` | Keyset pagination, FastAPI CRUD, GraphQL depth limits, SSE, WS | 73 |
| `33_practical_engineering_dsa_patterns.txt` | Circular buffers, LRU, Trie, tree serialization, bitwise DP | 100 |
| **Total** | **33 modular domain files** | **2,472 pairs** |

---

## Quickstart

### Prerequisites
- Python 3.10+ (Windows / Linux / macOS)

### 1. Installation
```powershell
# Clone the repository
git clone https://github.com/AsutoshMishra-Engineer/Tiny-Brain.git
cd Tiny-Brain

# Create virtual environment and install dependencies
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

### 2. Launch
Run the unified launcher on Windows:
```cmd
start_tinybrain.bat
```
Choose from:
- `[1]` Start Web Server and Open Browser UI (`http://localhost:8000`)
- `[2]` Start Interactive Terminal Chat Shell (CLI)
- `[3]` Start Server with Cloudflare Public Tunnel
- `[4]` Run Full Test Suite

Or run manually:
```powershell
# Start local web API server
venv\Scripts\python.exe -m uvicorn deploy.app:app --host 127.0.0.1 --port 8000

# Or run terminal CLI chat
venv\Scripts\python.exe -m src.generate
```

### 3. Run Tests
```powershell
venv\Scripts\python.exe -m pytest -q
```
*(All 225 unit, synthesizer, and end-to-end integration tests execute in ~2 minutes).*

---

## Project Structure

```
.
├── checkpoints/              # Trained PyTorch model weights (best_model.pt)
├── data/
│   ├── corpus/               # 32 modular Q&A text files (2,372 pairs)
│   ├── sessions.json         # Local conversation persistence
│   └── vocab.json            # Character vocabulary mapping
├── deploy/
│   ├── app.py                # FastAPI production web server
│   ├── Dockerfile            # Container definition for cloud deployment
│   └── requirements.txt      # Minimal production dependencies
├── scripts/
│   ├── build_related.py      # Follow-up question index generator
│   └── import_dataset.py     # Corpus dataset importer and validator
├── src/
│   ├── dataset.py            # PyTorch dataset loader and batch generator
│   ├── generate.py           # Interactive CLI shell
│   ├── inference.py          # Unified inference Engine and tool dispatcher
│   ├── knowledge.py          # Pure Python TF-IDF search engine
│   ├── model.py              # Causal Transformer architecture
│   ├── synthesizer.py        # Multi-language code and persona synthesizer
│   ├── tokenizer.py          # Printable ASCII character tokenizer
│   └── train.py              # PyTorch training loop with atomic save
├── tests/
│   ├── test_agent.py         # End-to-end agent and API tests
│   ├── test_synthesizer.py   # Algorithmic code synthesizer tests
│   └── test_tinybrain.py     # Corpus quality, model, and engine tests
├── web/
│   ├── format.js             # Client-side Markdown and code formatter
│   ├── index.html            # Responsive editorial chat interface
│   ├── related.json          # Precomputed follow-up chip index
│   └── supabase_setup.sql    # Optional database schema for user chat sync
├── README.md                 # Complete project documentation
├── requirements.txt          # Consolidated dependencies
├── start_tinybrain.bat       # Unified launcher script
└── wrangler.jsonc            # Cloudflare Workers configuration
```

---

## Security & Token Protection

Tiny Brains strictly separates secrets and deployment credentials from the codebase.
- **No Embedded Credentials**: No API keys, Cloudflare tokens, or database credentials are kept in this repository.
- **Account Isolation**: Cloning or inspecting this repository does not give access to the author's Cloudflare account or AI quotas.
- For complete details on secret isolation and vulnerability reporting, see [SECURITY.md](SECURITY.md).

---

## License & Intellectual Property Protection

Copyright (c) 2026 **Asutosh Mishra**. All Rights Reserved.

This project is licensed under the **Tiny Brains Source-Available & Evaluation License (v1.0)**.
- **Permitted**: Anyone is free to read, inspect, audit, benchmark, and run the software locally for personal educational and evaluation purposes.
- **Prohibited**: Commercial exploitation, unauthorized SaaS hosting, redistribution, rebranding, and code piracy without express written authorization are strictly forbidden.

See [LICENSE](LICENSE) for the full legal terms.
