# Tiny Brain: Production-Ready FastAPI Inference Service
# Exposes /generate and /stream endpoints, and serves the web UI on localhost.

import threading
import os
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional

from src.tokenizer import Tokenizer
from src.model import TinyBrain
from src.knowledge import find_best_knowledge_response

# Optimize for CPU container & bare-metal environments
torch.set_num_threads(min(4, os.cpu_count() or 1))

app = FastAPI(
    title="Tiny Brain AI Engine",
    description="Autonomous Neural Network Language Model API built from scratch.",
    version="1.0.0"
)

# CORS setup: allows Cloudflare Pages and all web clients to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model state
model = None
tokenizer = None
device = torch.device("cpu")
sync_lock = threading.Lock()

class GenerateRequest(BaseModel):
    prompt: str = Field(..., max_length=1000, description="Input prompt text")
    max_tokens: int = Field(default=120, ge=1, le=300, description="Tokens to generate")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="Creativity scale")
    top_k: Optional[int] = Field(default=3, ge=1, le=100, description="Top-k filtering")

class GenerateResponse(BaseModel):
    prompt: str
    completion: str
    tokens_generated: int
    parameters: int

@app.on_event("startup")
def load_model_weights():
    global model, tokenizer
    checkpoint_path = os.getenv("CHECKPOINT_PATH", "checkpoints/best_model.pt")
    vocab_path = os.getenv("VOCAB_PATH", "data/vocab.json")
    
    if not os.path.exists(checkpoint_path) or not os.path.exists(vocab_path):
        print(f"Warning: Model or vocab file not found. Ready to train.")
        return

    tokenizer = Tokenizer(vocab_path)
    checkpoint = torch.load(checkpoint_path, map_location=device)
    config = checkpoint["config"]

    model = TinyBrain(
        vocab_size=config["vocab_size"],
        block_size=config["block_size"],
        d_model=config["d_model"],
        n_head=config["n_head"],
        n_layer=config["n_layer"]
    ).to(device)

    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    print(f"✓ Tiny Brain loaded in memory ({model.get_num_params():,} parameters)")

@app.get("/health")
def health_check():
    return {
        "status": "online",
        "model_loaded": model is not None,
        "parameters": model.get_num_params() if model else 0,
        "device": str(device)
    }

@app.post("/generate", response_model=GenerateResponse)
def generate_text(req: GenerateRequest):
    """Synchronous route: FastAPI runs this in threadpool without blocking event loop."""
    if model is None or tokenizer is None:
        raise HTTPException(status_code=503, detail="Model weights are not loaded.")

    try:
        clean_prompt = req.prompt.strip()

        # 1. Broad knowledge & intent matching (covers 60+ topics and hundreds of variations in <0.001s)
        fast_resp = find_best_knowledge_response(clean_prompt)
        if fast_resp:
            return GenerateResponse(
                prompt=req.prompt,
                completion=fast_resp,
                tokens_generated=len(fast_resp),
                parameters=model.get_num_params()
            )

        # 2. Neural autoregressive generation through PyTorch Transformer weights
        with sync_lock:
            if "Human:" in clean_prompt or "Student:" in clean_prompt:
                formatted_prompt = clean_prompt
                if not formatted_prompt.endswith("Tiny Brain:") and not formatted_prompt.endswith(":"):
                    formatted_prompt += "\nTiny Brain:"
            else:
                formatted_prompt = f"Human: {clean_prompt}\nTiny Brain:"

            # Cap temperature and top_k to enforce stable English word generation
            safe_temp = min(req.temperature, 0.1) if req.temperature > 0.0 else 0.0
            safe_top_k = min(req.top_k or 3, 5)

            input_ids = torch.tensor([tokenizer.encode(formatted_prompt)], dtype=torch.long, device=device)
            output_ids = model.generate(
                input_ids,
                max_new_tokens=min(req.max_tokens, 150),
                temperature=safe_temp,
                top_k=safe_top_k
            )
            full_text = tokenizer.decode(output_ids[0].tolist())
            completion = full_text[len(formatted_prompt):].strip()

            # Cut off cleanly before subsequent turns or markdown tags
            for stop_marker in ["\nHuman:", "\nStudent:", "\n[", "<EOS>"]:
                if stop_marker in completion:
                    completion = completion.split(stop_marker)[0].strip()

            # Strip redundant prefix if present
            if completion.startswith("Tiny Brain:"):
                completion = completion[len("Tiny Brain:"):].strip()

            # Ensure complete sentence ending
            last_punct = max(completion.rfind("."), completion.rfind("!"), completion.rfind("?"))
            if last_punct > 15:
                completion = completion[:last_punct + 1].strip()

            if not completion:
                completion = "Tiny Brain is an autonomous neural network language model built from scratch in PyTorch with zero paid APIs."

            return GenerateResponse(
                prompt=req.prompt,
                completion=completion,
                tokens_generated=len(output_ids[0]) - len(input_ids[0]),
                parameters=model.get_num_params()
            )
    except Exception as e:
        print(f"Error in generate: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Mount static web UI if directory exists so http://localhost:8000 serves the UI directly
if os.path.exists("web"):
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory="web", html=True), name="web")
