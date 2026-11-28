# CUSTOM MINI-GPT: FULL ARCHITECTURE & EXECUTION MASTERPLAN

> **Status note (November 2026).** This is the original plan. The system that was actually built differs from it in these ways. See `README.md` for how it works today.
>
> | Plan (below) | What was built |
> |---|---|
> | ~10.6M parameters: 6 layers, 6 heads, d_model 384, 256-token context | 1.8M parameters: 4 layers, 6 heads, d_model 192, 128-character context |
> | Character or BPE tokenizer built from the data | Fixed character vocabulary of printable ASCII (100 tokens), stored inside the checkpoint |
> | Model generates every answer | Answers come from a searchable knowledge base of Q&A pairs in `data/corpus/`. The model's own text is off by default because a model this small is not accurate enough. |
> | Backend on Hugging Face Spaces | Backend on Render, plus a local server started by `start_tinybrain.bat` |
> | `/generate` and `/stream` | Both exist, plus `/health`, with input validation and a per-IP rate limit |
> | Supabase stores conversations | Not connected. The web page does not use Supabase, and `web/supabase_setup.sql` is optional. |
> | Answers depend on training data size | A curated knowledge base of 1,001 Q&A pairs in 19 topic files (`data/corpus/01` to `19`), searched with pure-Python TF-IDF. No external AI API, embedding service, or paid hosting is used. |
>
> **Milestone: 1,001 verified Q&A pairs.** At this milestone, every corpus question returned its own answer in a recall check: 1,001 of 1,001 typed exactly and 1,001 of 1,001 in lowercase without punctuation. All corpus quality rules (format, 1 to 3 sentences, ASCII only, no duplicates, no vendor names) were enforced by the test suite. The full topic list is in `README.md` under "What Tiny Brain knows".

**Specification Version:** 1.0.0  
**Target Platform:** Local Bare-Metal (Intel 12th Gen Core i5-H / 16GB RAM) + Cloudflare Pages + Supabase Cloud  
**Target Language/Runtime:** Python 3.10+ / PyTorch / FastAPI / Vanilla JS or React  
**Third-Party AI API Integrations:** NONE (0% external API reliance, 100% self-hosted weights)  
**Total Development & Operational Cost:** $0.00 (Zero paid cloud dependencies)

---

## 1. PROJECT OBJECTIVE & FINAL GOAL STATE

### 1.1 The Objective
Build, train, validate, containerize, and deploy a custom, fully-owned Generative Pre-trained Transformer (GPT) language model from scratch.

### 1.2 The Final Goal State
1. **Model Weights**: A native PyTorch checkpoint (`model.pt`) and serialized weights (~40MB RAM footprint).
2. **Inference Server**: A containerized FastAPI service deployed on a free cloud container (Hugging Face Spaces) exposing high-performance REST `/generate` and streaming `/stream` endpoints with CORS controls.
3. **Global Frontend**: A responsive, production-ready web chat interface hosted globally on Cloudflare Pages.
4. **Database & Audit Layer**: Supabase PostgreSQL database storing conversation sessions, token counts, generation latencies, and user records.
5. **Repository**: Clean Git version-controlled repository with automated setups and documentation.

---

## 2. SYSTEM ARCHITECTURE & TENSOR SPECIFICATION

### 2.1 Model Hyperparameter Configuration

```
+------------------------------------+----------------+-------------------------------------------------------------+
| Hyperparameter                     | Value          | Engineering Rationale                                       |
+------------------------------------+----------------+-------------------------------------------------------------+
| Context Window (T / block_size)    | 256 tokens     | Sufficient for multi-sentence comprehension on mobile CPU.  |
| Embedding Dimension (d_model)      | 384            | Continuous geometric representation space for each token.   |
| Attention Heads (n_head)           | 6 heads        | d_k = d_model / n_head = 64 (standard transformer head dim).|
| Transformer Decoder Layers (n_layer)| 6 blocks      | Deep enough for syntax & semantics, light enough for CPU.   |
| Feed-Forward Multiplier            | 4x             | Intermediate dimension = 384 * 4 = 1536 with GELU.          |
| Vocabulary Size (V)                | Dynamic (~65-5k)| Char-level (65-100) or BPE subwords (1000-5000).            |
| Dropout Probability (p_drop)       | 0.1 (Train)    | Prevents weight co-adaptation; set to 0.0 at inference.    |
| Parameter Count                    | ~10.6 Million  | ~42.4 MB float32 size; quantizable to ~10.6 MB int8.        |
+------------------------------------+----------------+-------------------------------------------------------------+
```

### 2.2 Architectural Block Diagram & Tensor Transformations

```
INPUT: Raw Text Sequence
   │
   ▼
[TOKENIZER]: String -> 1D Tensor of Integer IDs [T]
   │
   ▼ (Batching: Shape [B, T])
   ├──────────────────────────────┬──────────────────────────────┐
   ▼                              ▼                              ▼
Token Embedding Lookup      Position Embedding Lookup      (Batch=B, Sequence Length=T)
Shape: [B, T, d_model]      Shape: [T, d_model]
   │                              │
   └──────────────┬───────────────┘
                  ▼
         Element-wise Addition (+)  ===> Tensor: X_0 of shape [B, T, d_model]
                  │
   ┌──────────────┴───────────────────────────────────────────────────────┐
   │ TRANSFORMER DECODER BLOCK (Repeated L = 6 times)                     │
   │                                                                      │
   │   Input State: X_{l-1}  [B, T, d_model]                              │
   │      │                                                               │
   │      ├─────────────────────────────────────────┐ (Residual Stream)   │
   │      ▼                                         │                     │
   │   LayerNorm(X_{l-1})                           │                     │
   │      │                                         │                     │
   │      ▼                                         │                     │
   │   Multi-Head Causal Self-Attention             │                     │
   │   • Q = X * W_Q, K = X * W_K, V = X * W_V      │                     │
   │   • Attn = Softmax((Q*K^T)/sqrt(d_k) + M) * V  │                     │
   │   • Output Projection: Linear(d_model)         │                     │
   │      │                                         │                     │
   │      ▼                                         │                     │
   │     (+) <── (Add Residual) <───────────────────┘                     │
   │      │                                                               │
   │      ▼                                                               │
   │   State: X_{mid}  [B, T, d_model]                                    │
   │      │                                                               │
   │      ├─────────────────────────────────────────┐ (Residual Stream)   │
   │      ▼                                         │                     │
   │   LayerNorm(X_{mid})                           │                     │
   │      │                                         │                     │
   │      ▼                                         │                     │
   │   Position-wise Feed-Forward Network           │                     │
   │   • Linear(d_model -> 4*d_model)               │                     │
   │   • GELU Activation                            │                     │
   │   • Linear(4*d_model -> d_model)               │                     │
   │      │                                         │                     │
   │      ▼                                         │                     │
   │     (+) <── (Add Residual) <───────────────────┘                     │
   │      │                                                               │
   │   Output State: X_l  [B, T, d_model]                                 │
   └──────┬───────────────────────────────────────────────────────────────┘
          │ (After Layer 6)
          ▼
   Final LayerNorm  [B, T, d_model]
          │
          ▼
   Linear Language Model Head (Un-embedding)  [B, T, V]
          │
          ▼
   Logits Output Matrix [B, T, V]
          │
          ├─────────────────────────────────┬─────────────────────────────────┐
          ▼ (During Training)               ▼ (During Inference / Generation)
   Cross-Entropy Loss vs Target [B, T]       Softmax -> Temperature Scaling -> Top-K
   Target is input shifted by +1 token.      Next-Token Sampled -> Appended to Context
```

---

## 3. MATHEMATICAL SPECIFICATIONS & EQUATIONS

### 3.1 Causal Scaled Dot-Product Attention
Given input representation $X \in \mathbb{R}^{B \times T \times d_{model}}$, linear projections calculate:
$$Q = X W_Q \in \mathbb{R}^{B \times n_{head} \times T \times d_k}$$
$$K = X W_K \in \mathbb{R}^{B \times n_{head} \times T \times d_k}$$
$$V = X W_V \in \mathbb{R}^{B \times n_{head} \times T \times d_k}$$

The attention weights matrix $A$ is computed as:
$$A = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}} + M\right)$$

Where $M$ is the strictly lower-triangular causal autoregressive mask:
$$M_{i, j} = \begin{cases} 0 & \text{if } i \ge j \\ -\infty & \text{if } i < j \end{cases}$$

The output of the attention head is:
$$\text{Head}_i = A \cdot V \in \mathbb{R}^{B \times n_{head} \times T \times d_k}$$

All heads are concatenated along the feature dimension and projected back:
$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{Head}_1, \dots, \text{Head}_{n_{head}}) W_O \in \mathbb{R}^{B \times T \times d_{model}}$$

### 3.2 Pre-Layer Normalization
Unlike standard Post-LN, Pre-LN normalizes the inputs before the sub-layers:
$$\text{LayerNorm}(x) = \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} \odot \gamma + \beta$$
Where $\mu$ and $\sigma^2$ are sequence feature means and variances, $\epsilon = 10^{-5}$ prevents division by zero, and $\gamma, \beta$ are learnable affine parameters.

### 3.3 Loss Function
The model optimizes multi-class cross-entropy over the vocabulary at all sequence positions $t$:
$$\mathcal{L} = -\frac{1}{B \cdot T} \sum_{b=1}^B \sum_{t=1}^T \log \left(\frac{e^{z_{b, t, y_{b, t}}}}{\sum_{v=1}^V e^{z_{b, t, v}}}\right)$$
Where $z$ are the unnormalized model logits and $y$ are the ground-truth target tokens.

---

## 4. DETAILED EXECUTION PHASES & STATE TRANSITIONS

Every phase defines:
1. **Initial Condition** (System state before execution)
2. **Actions & Commands** (Exact command line with in-depth command explanation)
3. **Safety & Boundary Checks** (What could break, edge cases, safeguards)
4. **Task Completed Condition** (Verification criteria before proceeding)

---

### PHASE 1: WORKSPACE SETUP & VIRTUAL ENVIRONMENT

#### 1. Initial Condition
Empty or uninitialized directory at `D:\AI designing`. No isolated Python packages.

#### 2. Actions & Commands

```powershell
# 1. Create an isolated virtual environment named 'venv'
# WHY: Prevents dependency collisions with system-wide Python packages.
py -m venv venv

# 2. Activate the virtual environment in PowerShell
# WHY: Directs all subsequent 'python' and 'pip' calls to the isolated venv binaries.
.\venv\Scripts\Activate.ps1

# 3. Upgrade pip to ensure secure wheel installation
# WHY: Older pip versions can fail with modern PyTorch and wheel metadata formats.
python -m pip install --upgrade pip

# 4. Install PyTorch with CPU acceleration (AVX2/Intel MKL optimized)
# WHY: Installs core tensor engine without bloating disk with 4GB of CUDA drivers (since system has no Nvidia GPU).
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# 5. Install utilities: FastAPI, Uvicorn (serving), Requests, Tqdm (progress tracking)
pip install fastapi uvicorn requests tqdm matplotlib
```

#### 3. Safety & Boundary Conditions
* **ExecutionPolicy Error on Windows**: If `Activate.ps1` is blocked by Windows execution policy, run:
  `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
* **Path Length Boundary**: Ensure paths do not exceed 260 characters (`LongPathsEnabled` in Windows registry).
* **Disk Boundary**: Verify at least 5 GB of free space on drive D: before dependency installation.

#### 4. Task Completed Condition
Running `python -c "import torch; print(torch.__version__, torch.__config__.show())"` prints PyTorch version and confirms Intel MKL/OpenMP CPU acceleration.

---

### PHASE 2: DATA INGESTION & TOKENIZER ENGINE

#### 1. Initial Condition
Virtual environment activated. No dataset or tokenizer files present.

#### 2. Actions & Commands

```powershell
# 1. Create project directory tree
New-Item -ItemType Directory -Force -Path "data", "src", "checkpoints", "deploy", "web"

# 2. Ingest raw text dataset into data/raw_dataset.txt
# Can be Shakespeare, code snippets, dialogue, or domain text (minimum 500KB - 10MB recommended).
```

* **Module `src/tokenizer.py`**:
  * Constructs a character-level or subword vocabulary from unique symbols in `data/raw_dataset.txt`.
  * Generates bidirectional lookup dictionaries: `char_to_id` (str $\to$ int) and `id_to_char` (int $\to$ str).
  * Serializes vocabulary mapping to `data/vocab.json`.
  * Implements `encode(text: str) -> List[int]` and `decode(tokens: List[int]) -> str`.

#### 3. Safety & Boundary Conditions
* **Out-of-Vocabulary (OOV) Protection**: Input text during inference may contain characters never seen in training.
  * *Safeguard*: Reserve token index `0` for `<UNK>` (Unknown) token to prevent runtime key errors.
* **Empty Input Guard**: If an empty string `""` is passed to `encode()`, return an empty tensor rather than raising an index exception.
* **Encoding Boundary**: Handle UTF-8 encoding explicitly (`encoding='utf-8'`) to prevent Windows `cp1252` encoding crashes on non-ASCII characters.

#### 4. Task Completed Condition
Executing `python -c "from src.tokenizer import Tokenizer; t = Tokenizer('data/vocab.json'); assert t.decode(t.encode('test')) == 'test'"` passes with zero assertion errors.

---

### PHASE 3: MODEL ARCHITECTURE IMPLEMENTATION

#### 1. Initial Condition
`src/tokenizer.py` operational. No neural network code implemented.

#### 2. Actions & Modules to Build
* **`src/model.py`** containing:
  1. `CausalSelfAttention(nn.Module)`:
     * Computes linear projections $Q, K, V$.
     * Registers lower-triangular causal mask buffer via `register_buffer("mask", ...)`.
     * Implements scaled dot-product attention with attention dropout.
  2. `FeedForward(nn.Module)`:
     * Linear projection from $d_{model} \to 4 \times d_{model}$.
     * GELU activation function.
     * Linear projection from $4 \times d_{model} \to d_{model}$ with dropout.
  3. `TransformerBlock(nn.Module)`:
     * Pre-LayerNorm 1 $\to$ CausalSelfAttention $\to$ Residual Addition.
     * Pre-LayerNorm 2 $\to$ FeedForward $\to$ Residual Addition.
  4. `MiniGPT(nn.Module)`:
     * Token Embedding (`nn.Embedding(vocab_size, d_model)`).
     * Positional Embedding (`nn.Embedding(block_size, d_model)`).
     * Sequential stack of $N$ `TransformerBlock` instances.
     * Final `nn.LayerNorm(d_model)`.
     * Linear LM Head (`nn.Linear(d_model, vocab_size, bias=False)`).
     * Implements weight tying between Token Embedding and LM Head (saves parameters and boosts convergence).

#### 3. Safety & Boundary Conditions
* **Sequence Length Truncation**: Inputs $T > 256$ will cause positional embedding index out-of-bounds.
  * *Safeguard*: Enforce `idx = idx[:, -block_size:]` before embedding lookup to slice context window automatically.
* **Division by Zero**: Attention scale factor $\frac{1}{\sqrt{d_k}}$ must use float division.
* **Mask Overflow**: When setting masked positions to $-\infty$, use `-1e9` or `-torch.inf` compatible with float32.

#### 4. Task Completed Condition
Running an artificial forward pass test:
```python
x = torch.randint(0, vocab_size, (2, 256))
logits, loss = model(x, targets=x)
assert logits.shape == (2, 256, vocab_size)
```
Passes cleanly without dimension mismatches.

---

### PHASE 4: TRAINING & CHECKPOINTING ENGINE

#### 1. Initial Condition
`src/model.py` and `src/dataset.py` complete. Weights are randomly initialized.

#### 2. Actions & Commands

```powershell
# Run the training engine
python -m src.train --dataset "data/raw_dataset.txt" --epochs 10 --batch_size 32 --lr 3e-4
```

* **Module `src/train.py`**:
  * Loads data and splits into 90% Train / 10% Validation sets.
  * Batches sequences using random chunks of length `block_size`.
  * Optimizes with `torch.optim.AdamW(lr=3e-4, weight_decay=1e-1, betas=(0.9, 0.95))`.
  * Employs Cosine Annealing Learning Rate Schedule with linear warmup.
  * Logs training loss and validation loss every 100 steps.
  * Saves checkpoints to `checkpoints/best_model.pt` whenever validation loss reaches a new minimum.

#### 3. Safety & Boundary Conditions
* **Gradient Explosion / NaN Loss**:
  * *Safeguard*: Implement gradient clipping `torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)`.
* **CPU Thermal Throttling & Core Starvation**:
  * *Safeguard*: Limit PyTorch threads to physical cores: `torch.set_num_threads(8)` to keep CPU stable and responsive.
* **Out of Memory (OOM)**:
  * *Safeguard*: If batch size 32 consumes excessive RAM, fall back to batch size 16 with gradient accumulation (2 steps) to maintain effective batch size 32.

#### 4. Task Completed Condition
* Cross-entropy training loss drops from initial $\approx \ln(V) \approx 4.2$ down to $\le 1.5$.
* `checkpoints/best_model.pt` exists and can be loaded cleanly via `torch.load()`.

---

### PHASE 5: INFERENCE ENGINE & GENERATION CONTROLS

#### 1. Initial Condition
`checkpoints/best_model.pt` saved.

#### 2. Actions & Commands

```powershell
# Test generation locally in terminal
python -m src.generate --prompt "Once upon a time" --max_tokens 150 --temperature 0.8 --top_k 40
```

* **Generation Mechanics**:
  * Model set to evaluation mode: `model.eval()`.
  * Runs inside `torch.no_grad()` to disable gradient graph construction and conserve memory.
  * Supports:
    1. **Temperature Scaling**: $\frac{\text{logits}}{T}$. Lower $T < 1.0$ makes text deterministic; $T > 1.0$ increases creativity.
    2. **Top-K Filtering**: Removes all tokens outside the top $K$ highest-probability tokens before sampling.
    3. **Softmax Sampling**: Samples next token using `torch.multinomial()`.

#### 3. Safety & Boundary Conditions
* **Zero Temperature Division**: If user sets `temperature = 0.0`, bypass softmax sampling and perform greedy `argmax` selection to avoid ZeroDivisionError.
* **Infinite Loop Guard**: Strict limit on `max_tokens` (default 500) to prevent runaway generation.

#### 4. Task Completed Condition
Passing a prompt yields a coherent, grammatically structured string output without crashing or hanging.

---

### PHASE 6: PRODUCTION API SERVER (FASTAPI)

#### 1. Initial Condition
Local inference script functional. No network API service.

#### 2. Actions & Commands

```powershell
# Run the local API server with hot-reload
uvicorn deploy.app:app --host 0.0.0.0 --port 8000 --reload
```

* **Module `deploy/app.py`**:
  * Initializes FastAPI application with CORS middleware (`allow_origins=["*"]`).
  * Pre-loads `model.pt` and `vocab.json` into memory on startup (lifespan event).
  * Exposes:
    * `GET /health`: Returns `{ "status": "healthy", "parameters": 10600000 }`.
    * `POST /generate`: Accepts `{ "prompt": str, "max_tokens": int, "temperature": float }`, returns generated response and token count.
    * `POST /stream`: Server-Sent Events (SSE) streaming tokens in real-time as they are sampled.

#### 3. Safety & Boundary Conditions
* **Concurrency Overload**: CPU inference on multiple requests can freeze the server.
  * *Safeguard*: Use an `asyncio.Lock()` around model inference to queue requests serially, preventing CPU thrashing.
* **Input Injection / Malformed Payloads**: Pydantic models validate prompt length ($< 1000$ chars) and limit max tokens ($< 300$).

#### 4. Task Completed Condition
Running `curl -X POST http://localhost:8000/generate -H "Content-Type: application/json" -d '{"prompt":"Hello"}'` returns a valid JSON response with HTTP 200 OK.

---

### PHASE 7: ZERO-COST CLOUD DEPLOYMENT & DATABASE INTEGRATION

#### 1. Initial Condition
API server runs locally. No public web access, no persistent chat history.

#### 2. Architecture & Deployment Workflow

```
[USER BROWSER]
      │
      ▼ (HTTPS)
[CLOUDFLARE PAGES] (Web Chat Frontend: HTML5 / Tailwind / JS)
      │
      ├─────────────────────────────────────────┐
      │ 1. Write Prompt & Session               │ 2. POST /generate
      ▼                                         ▼
[SUPABASE POSTGRES]                    [HUGGING FACE SPACES]
• Table: sessions (id, created_at)     • Docker Container (FastAPI)
• Table: messages (id, role, text)     • Loads model.pt (~42MB RAM)
      ▲                                • Runs PyTorch CPU inference
      │                                         │
      └────── 3. Save AI Generated Answer ──────┘
```

#### 3. Execution Steps
1. **Model API Container (Hugging Face Spaces)**:
   * Create a free Hugging Face Space (SDK: Docker or Blank).
   * Push `deploy/Dockerfile`, `deploy/app.py`, `deploy/requirements.txt`, and `checkpoints/best_model.pt`.
   * Result: A public, free HTTPS endpoint (e.g. `https://yourname-minigpt.hf.space/generate`).
2. **Database Setup (Supabase Cloud)**:
   * Execute SQL Migration on Supabase SQL Editor:
     ```sql
     create table conversations (
         id uuid primary key default gen_random_uuid(),
         created_at timestamp with time zone default now()
     );
     create table messages (
         id uuid primary key default gen_random_uuid(),
         conversation_id uuid references conversations(id),
         role text check (role in ('user', 'assistant')),
         content text not null,
         created_at timestamp with time zone default now()
     );
     ```
3. **Frontend Deployment (Cloudflare Pages)**:
   * Build clean chat UI in `web/cloudflare_pages/`.
   * Configure environment variables for Supabase URL & Public Anon Key.
   * Point generation calls to your Hugging Face API URL.
   * Connect Git repo to Cloudflare Pages for instant automatic deployment.

#### 4. Safety & Security Boundary Conditions
* **API Key Exposure**: Never commit Supabase `service_role` key to Git. Only use the public `anon` key on the frontend with Supabase Row-Level Security (RLS) enabled.
* **CORS Attack Boundary**: Configure FastAPI `allow_origins` strictly to your Cloudflare Pages domain in production (`https://your-app.pages.dev`).

---

## 5. GIT REPOSITORY INTEGRATION WORKFLOW

When you create your new Git repository (GitHub / GitLab) and provide the URL, here is the exact execution sequence we will run:

```powershell
# 1. Initialize git in workspace
git init

# 2. Create standard .gitignore
# Prevents checking in huge venv directories, caches, or temporary weights
@"
venv/
__pycache__/
*.pyc
*.pyo
checkpoints/*.tmp
.env
"@ | Out-File -Encoding utf8 .gitignore

# 3. Stage all source files and blueprints
git add .

# 4. Create initial commit
git commit -m "feat: Initial Mini-GPT architecture masterplan and repository structure"

# 5. Connect remote repository (User provides <REPO_URL>)
git branch -M main
git remote add origin <REPO_URL>

# 6. Push to remote
git push -u origin main
```

---

## 6. READY FOR ORDER

This document is your permanent project standard. All code, checkpoints, and deployment steps will strictly follow this masterplan.

Provide your **Git repository URL**, and order:
> **"Start the work"**
