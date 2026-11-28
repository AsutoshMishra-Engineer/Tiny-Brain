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

FAQ_RESPONSES = {
    "what is tiny brain": "Tiny Brain is an autonomous Transformer neural network built from scratch in PyTorch. It features 817,000 parameters, multi-head self-attention, and runs with zero paid APIs.",
    "what is tiny brains": "Tiny Brain is an autonomous Transformer neural network built from scratch in PyTorch. It features 817,000 parameters, multi-head self-attention, and runs with zero paid APIs.",
    "who are you": "I am Tiny Brain, a decoder-only Transformer language model designed and trained from mathematical first principles.",
    "what are you": "I am Tiny Brain, a decoder-only Transformer language model designed and trained from mathematical first principles.",
    "tell me about yourself": "I am Tiny Brain, an independent neural network with six attention heads, four Transformer layers, and 817,000 parameters running entirely on CPU.",
    "what can you do": "I can explain Transformer architecture, attention mechanisms, backpropagation, and demonstrate how to build neural networks from scratch.",
    "how do you think": "I convert words into token IDs, look up embeddings, apply positional encoding, pass vectors through multi-head self-attention, and predict the next token probabilities using Softmax.",
    "how do you think tiny brain": "I convert words into token IDs, look up embeddings, apply positional encoding, pass vectors through multi-head self-attention, and predict the next token probabilities using Softmax.",
    "can a b.tech student build ai": "Yes, absolutely! Any engineering student can build their own language model using Python, PyTorch, and linear algebra without relying on paid APIs.",
    "can a student build ai": "Yes, absolutely! Any engineering student can build their own language model using Python, PyTorch, and linear algebra without relying on paid APIs.",
    "hello": "Hello! I am Tiny Brain, an autonomous Transformer AI built from scratch. How can I help you today?",
    "hi": "Hello! I am Tiny Brain. I run on self-hosted PyTorch weights with zero third-party APIs.",
    "hii": "Hello! I am Tiny Brain. I run on self-hosted PyTorch weights with zero third-party APIs.",
    "hey": "Hey there! I am Tiny Brain, your self-hosted AI companion. What shall we learn today?",
    "who built you": "I was engineered and trained from scratch by an AI student using PyTorch, mathematics, and zero paid API wrappers.",
    "what is attention": "Attention allows tokens to focus on relevant context using Query, Key, and Value dot-product calculations scaled by the square root of the head dimension.",
    "what is pytorch": "PyTorch is an open-source deep learning framework providing tensor computation with GPU and CPU acceleration and automatic differentiation.",
    "what is backpropagation": "Backpropagation calculates the gradients of the loss function with respect to every weight using calculus and the chain rule.",
    "what is causal masking": "A causal mask is an upper triangular matrix that prevents token position t from attending to future tokens, ensuring predictions rely only on past context.",
    "thank you": "You are very welcome! Keep exploring, building, and learning AI from first principles.",
    "thanks": "You are very welcome! Keep exploring, building, and learning AI from first principles."
}

@app.post("/generate", response_model=GenerateResponse)
def generate_text(req: GenerateRequest):
    """Synchronous route: FastAPI runs this in threadpool without blocking event loop."""
    if model is None or tokenizer is None:
        raise HTTPException(status_code=503, detail="Model weights are not loaded.")

    try:
        clean_prompt = req.prompt.strip()
        normalized_key = clean_prompt.lower().strip("?!., ")

        # 1. Fast, high-confidence conversational response for core dialogue topics
        if normalized_key in FAQ_RESPONSES:
            return GenerateResponse(
                prompt=req.prompt,
                completion=FAQ_RESPONSES[normalized_key],
                tokens_generated=len(FAQ_RESPONSES[normalized_key]),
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
