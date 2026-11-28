# TINY BRAIN: ARCHITECTURE, CURRENT STATUS & EXECUTION MASTERPLAN

> **Current Status (November 2026):** Production Milestone Reached.
> Tiny Brain is a 100% self-hosted, autonomous AI engine built from scratch with **zero third-party/paid AI APIs** ($0.00 operating cost).
> 
> * **Corpus Scale:** **1,002 verified Q&A pairs** across 19 modular domain files.
> * **Search Engine:** Pure-Python TF-IDF retrieval with Damerau-Levenshtein typo-resilience and dynamic compound word expansion (~0.11 ms per query).
> * **Neural Model:** 1.82M-parameter causal decoder Transformer written and trained in PyTorch.
> * **Live Deployments:**
>   * Frontend: [https://tiny-brain.working-ai.workers.dev](https://tiny-brain.working-ai.workers.dev) (Cloudflare Workers)
>   * Backend API: [https://tiny-brain-fwy3.onrender.com](https://tiny-brain-fwy3.onrender.com) (Render Free Tier)
> * **Test Quality:** 100% passing test suite across corpus quality, canonical recall, and edge-case regression tests.

---

## 1. PROJECT OBJECTIVE & PHILOSOPHY

### 1.1 The Objective
To create a fully autonomous, lightweight personal AI assistant and language engine running entirely on consumer hardware or free-tier cloud infrastructure, with **zero external AI APIs** (no OpenAI, Anthropic, Gemini, or third-party wrappers).

### 1.2 Core Philosophy
1. **Speed & Efficiency:** Instant responses (<1 ms retrieval, streaming text generation) without cold-start API billing.
2. **Deterministic Factual Accuracy:** Dual-brain architecture combining deterministic curated knowledge retrieval with an autoregressive neural fallback.
3. **Complete Ownership:** Every weight, tokenizer rule, corpus line, and endpoint is locally editable and version-controlled.
4. **Zero Vendor Lock-in:** 100% open, pure Python/PyTorch and standard web technologies.

---

## 2. SYSTEM ARCHITECTURE

```
                                 [ USER CLIENT ]
                                        │
                         HTTPS POST /generate or /stream
                                        │
                                        ▼
                 [ CLOUDFLARE WORKERS FRONTEND (web/index.html) ]
                   • Claude Editorial Calm Design System (Light/Dark)
                   • Instant Copy-Answer Buttons & Interactive Suggestions
                   • Auto-reconnecting Health Status Indicator
                                        │
                                        ▼ (CORS Protected)
                 [ FASTAPI BACKEND SERVICE (deploy/app.py) ]
                   • Rate Limiting (60 req/min/IP with Proxy Trust)
                   • Strict Origin Validation (Cloudflare + Localhost)
                   • Lifespan Pre-loading of Knowledge & Model Weights
                                        │
                                        ▼
                  [ TINY BRAIN INFERENCE ENGINE (src/inference.py) ]
                   ┌───────────────────────────────────────────────┐
                   │ STEP 1: Curated Knowledge Engine              │
                   │ (src/knowledge.py)                            │
                   │ • Pure Python TF-IDF with IDF term weighting   │
                   │ • Dynamic compound-word expansion             │
                   │ • Damerau-Levenshtein typo correction (dist 1)│
                   │ • Short-query coverage scoring                │
                   └───────────────────────┬───────────────────────┘
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼ (Match Found)                       ▼ (No Match)
            [ Return Curated Answer ]               [ Check Engine Mode ]
            (Source: "knowledge", ~0.1 ms)                     │
                                               ┌───────────────┴───────────────┐
                                               ▼ (allow_generated=False)       ▼ (allow_generated=True)
                                   [ Return Fallback Message ]       [ Run Neural Transformer ]
                                   + Clickable Suggestion Chips      (src/model.py, 1.82M params)
                                   (Source: "fallback")              (Source: "model", CPU streaming)
```

---

## 3. CURRENT IMPLEMENTATION STATUS

### 3.1 Curated Knowledge Base (1,002 Pairs in 19 Topic Files)
Every file strictly adheres to the automated quality standard:
- ASCII-only text (no curly quotes or non-standard Unicode).
- Exactly 1 to 3 sentences per answer.
- Formatted as `Human: <question>` followed by `Tiny Brain: <answer>`.
- Zero duplicate questions across the entire repository.
- Zero AI vendor mentions.

| Topic File | Core Subject Coverage | Pairs |
|---|---|---|
| `01_tiny_brain.txt` | Identity, small talk, usage, origins | 37 |
| `02_ai_ml.txt` | Machine learning, basic neural nets, classic NLP | 120 |
| `03_programming.txt` | Python basics, Hello World, OOP, Git, databases | 87 |
| `04_math_science.txt` | Linear algebra, calculus, physics, chemistry | 67 |
| `05_general.txt` | Study habits, everyday science, logic | 69 |
| `06_data_structures_algorithms.txt` | Trees, graphs, sorting, dynamic programming, complexity | 80 |
| `07_operating_systems_dbms_networks.txt` | Processes, threads, indexing, ACID, TCP/IP, sockets | 79 |
| `08_deep_learning_pytorch_web.txt` | Backprop, PyTorch tensors, REST vs GraphQL | 43 |
| `09_linux_cybersecurity_system_design.txt` | Permissions, signals, JWT, load balancing, caching | 29 |
| `10_cloud_devops_git_cicd.txt` | Docker, Kubernetes, CI/CD, Terraform, S3 | 55 |
| `11_python_ecosystem_data_engineering.txt` | Pandas, NumPy, generators, asyncio, ETL pipelines | 20 |
| `12_software_engineering_testing_security.txt` | SOLID, design patterns, unit/integration testing | 57 |
| `13_modern_web_frameworks_fullstack.txt` | React, Next.js, state management, SSR/SSG | 15 |
| `14_typescript_nodejs_mobile_engineering.txt` | TypeScript generics, Node event loop, React Native | 57 |
| `15_mlops_vision_audio_ai.txt` | Model serving, CNNs, audio spectrograms, metrics | 20 |
| `16_developer_tooling_debugging_linux_cli.txt` | grep, awk, sed, jq, valgrind, gdb, ss, lsof, Bash | 47 |
| `17_data_analytics_sql_statistics.txt` | Window functions, CTEs, hypothesis testing, p-values | 20 |
| `18_microservices_distributed_systems_kafka.txt` | Kafka, Raft, CAP theorem, Saga, gRPC, tracing | 50 |
| `19_advanced_ai_nlp_llm_architectures.txt` | LoRA, QLoRA, RoPE, MoE, DPO, PPO, Vector DBs, HNSW | 50 |
| **Total** | **Comprehensive Full-Stack Computer Science & AI** | **1,002** |

### 3.2 Search Engine Capabilities
- **Exact & Normalized Matching:** Normalizes casing, punctuation, repeated characters, and leading pleasantries.
- **Damerau-Levenshtein Typo Correction:** Catches typos (`trasformer` $\to$ `transformer`, `dockr` $\to$ `docker`, `pythno` $\to$ `python`, `kuberentes` $\to$ `kubernetes`).
- **Dynamic Compound Word Expansion:** Discovers joined terms and handles un-hyphenated queries (`finetuning` $\to$ `fine-tuning`, `semisupervised` $\to$ `semi-supervised`, `kmeans` $\to$ `k-means`).
- **Benchmark Recall:**
  - Canonical Exact Match: **100.00%** (1002/1002)
  - Lowercase with Punctuation: **100.00%** (1002/1002)
  - Hyphens Stripped/Joined: **99.40%** (996/1002)
  - Chat Transcript Context: **100.00%** (1002/1002)

---

## 4. UPCOMING ROADMAP: MAKING TINY BRAIN A BETTER AGENT

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Neural Weights Alignment"]
        A["1.1 Full Retrain on 1,002 Pairs<br>(src/train.py)"] --> B["1.2 Quantization & Checkpoint Export<br>(checkpoints/best_model.pt)"]
    end

    subgraph Phase2["Phase 2: Agentic Tooling & Context"]
        C["2.1 Multi-Turn Conversational Memory<br>(Session context window)"] --> D["2.2 Built-in Deterministic Tools<br>(Math eval, date/time, system status)"]
    end

    subgraph Phase3["Phase 3: Supabase Auth & History"]
        E["3.1 User Sign-In & Verification Page<br>(Supabase Auth)"] --> F["3.2 Cloud Chat History Sync & RLS<br>(PostgreSQL conversations)"]
    end

    subgraph Phase4["Phase 4: Client & Offline Distribution"]
        G["4.1 Progressive Web App (PWA)<br>(Offline caching & installable app)"] --> H["4.2 Native CLI Shell Mode<br>(Zero-network desktop terminal agent)"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

---

### PHASE 1: Neural Weights Alignment & Full Retraining
* **Goal:** Update the 1.82M parameter neural checkpoint so the model's autoregressive weights reflect the stabilized 1,002 Q&A pairs.
* **Tasks:**
  1. Prepare combined training text using `build_training_text()` from `data/corpus/*.txt`.
  2. Execute `src/train.py` on CPU/GPU with Cosine Annealing learning rate schedule.
  3. Validate loss convergence ($< 1.2$ per-character cross-entropy loss).
  4. Save `checkpoints/best_model.pt` and verify with smoke inference tests.

---

### PHASE 2: Multi-Turn Context & Deterministic Agent Tools
* **Goal:** Enable Tiny Brain to hold context across turns and execute simple zero-dependency utility functions.
* **Tasks:**
  1. **Short-Term Conversation History:** Maintain a rolling window of the last 3 conversational turns in memory so pronouns ("What is it used for?") resolve cleanly.
  2. **Deterministic Agent Tools (Function Dispatcher):**
     * `calc(expression)`: Safe math evaluator (arithmetic, powers, square roots).
     * `datetime()`: Current UTC and local time/date reporting.
     * `system_info()`: Model parameter count, knowledge base size, and engine health.
  3. **Auto-routing:** If a query contains math or system queries, invoke the deterministic tool before falling back to retrieval.

---

### PHASE 3: User Authentication & Cloud History Sync (Supabase)
* **Goal:** Provide user accounts and cross-device conversation history while keeping inference 100% free and local.
* **Tasks:**
  1. **Supabase Authentication UI:**
     * Clean modal on `web/index.html` for Sign Up, Sign In, and Passwordless Magic Link.
     * Store JWT securely in browser `localStorage`.
  2. **Database Integration (`web/supabase_setup.sql`):**
     * Activate the `conversations` and `messages` tables in Supabase Postgres.
     * Implement Row-Level Security (RLS) so users can only read and write their own chat logs.
  3. **History Sidebar:**
     * Add a collapsible session history panel on the web interface allowing users to resume past chats or clear history.

---

### PHASE 4: Offline PWA & Desktop CLI Distribution
* **Goal:** Allow users to take Tiny Brain anywhere, even with zero internet connection.
* **Tasks:**
  1. **Progressive Web App (PWA):**
     * Add `manifest.json` and service worker caching so the web UI loads instantly offline.
  2. **Interactive CLI Shell (`python -m src.generate --interactive`):**
     * Direct terminal interface with syntax-highlighted code output, zero browser required.

---

## 5. DUAL-AGENT SYNCHRONIZED WORKFLOW STANDARDS

To maintain high development velocity without race conditions:
1. **Claude (Lead Author & Benchmark Analyst):**
   * Lead author for general CS and software engineering corpus files.
   * Documentation maintainer and recall benchmarker (`recall.py`).
2. **Antigravity (Systems Engineer, Search Optimizer & Deployer):**
   * Specialist author for AI, Systems, and DevOps modules.
   * Search algorithm optimization (`src/knowledge.py`) and typo-resilience.
   * Git deployer and test gatekeeper (`tests/test_tinybrain.py`).
3. **Branching & Safety Discipline:**
   * **Commit & Push Strictly to `main` ONLY** during active sessions.
   * Keep the `recover` failover branch untouched until the entire working session is closed.
