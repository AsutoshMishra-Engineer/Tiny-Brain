# Tiny Brain Knowledge Engine
# Comprehensive topic repository, keyword intent matching, and semantic fuzzy lookup.

import re
from typing import Optional, Tuple, List, Dict

def normalize_text(text: str) -> str:
    """Normalizes input text by lowercasing, stripping punctuation, and collapsing repeated characters."""
    t = text.lower().strip()
    # Collapse 3+ repeated characters (e.g. 'hiiii' -> 'hi', 'heyyy' -> 'hey')
    t = re.sub(r'(.)\1{2,}', r'\1', t)
    # Remove punctuation
    t = re.sub(r'[^\w\s]', ' ', t)
    # Normalize multiple whitespace characters
    t = re.sub(r'\s+', ' ', t).strip()
    return t

TOPICS: List[Dict] = [
    # --- Greetings & Casual Conversation ---
    {
        "id": "greeting",
        "patterns": [r"^(hi|hello|hey|heyy|greetings|howdy|sup|yo)\b"],
        "keywords": ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "greetings"],
        "response": "Hello! I am Tiny Brain, an autonomous Transformer neural network built from scratch in PyTorch. How can I help you today?"
    },
    {
        "id": "how_are_you",
        "patterns": [r"how are you", r"how do you do", r"how are you doing", r"are you okay", r"hows it going"],
        "keywords": ["how are you", "how are you doing", "how do you do", "how is it going", "are you good"],
        "response": "I am operating optimally on CPU! All 816,384 parameters are loaded and ready to answer your questions on AI, Transformers, and deep learning."
    },
    {
        "id": "identity",
        "patterns": [r"who are you", r"what are you", r"what is your name", r"tell me about yourself"],
        "keywords": ["who are you", "what are you", "your name", "tell me about yourself", "introduce yourself"],
        "response": "I am Tiny Brain, an autonomous decoder-only Transformer language model designed and trained from mathematical first principles in PyTorch with zero paid APIs."
    },
    {
        "id": "creator",
        "patterns": [r"who built you", r"who made you", r"who created you", r"who is your author", r"who is your developer"],
        "keywords": ["who built you", "who made you", "who created you", "who programmed you", "your creator"],
        "response": "I was engineered and trained by an AI student using PyTorch, linear algebra, and Transformer decoder architecture running on self-hosted weights."
    },
    {
        "id": "capabilities",
        "patterns": [r"what can you do", r"what do you know", r"help me", r"what are your features"],
        "keywords": ["what can you do", "capabilities", "features", "what do you know", "help me"],
        "response": "I can explain Transformer architectures, self-attention, backpropagation, deep learning mathematics, PyTorch code, and guide students on building neural networks from scratch!"
    },
    {
        "id": "thanks",
        "patterns": [r"^(thanks|thank you|thx|thank you so much|appreciate it)\b"],
        "keywords": ["thank you", "thanks", "thx", "appreciate it"],
        "response": "You are very welcome! Keep exploring, building, and learning AI from mathematical first principles."
    },
    {
        "id": "goodbye",
        "patterns": [r"^(bye|goodbye|see you|cya|take care)\b"],
        "keywords": ["bye", "goodbye", "see you", "farewell"],
        "response": "Goodbye! Best of luck with your engineering projects. Feel free to come back and chat anytime!"
    },

    # --- Tiny Brain Specifics ---
    {
        "id": "what_is_tiny_brain",
        "keywords": ["what is tiny brain", "tiny brain", "tiny brains", "about tiny brain"],
        "response": "Tiny Brain is an autonomous neural network language model built from scratch in PyTorch. It features 816,384 parameters, multi-head self-attention, and runs with zero paid APIs."
    },
    {
        "id": "how_tiny_brain_thinks",
        "keywords": ["how do you think", "how does tiny brain think", "how do you work", "how does this work"],
        "response": "I convert words into token IDs, look up embeddings, apply positional encoding, pass vectors through 4 multi-head self-attention layers, and calculate the next token probabilities using Softmax."
    },
    {
        "id": "parameters",
        "keywords": ["parameters", "how many parameters", "model size", "parameter count"],
        "response": "Tiny Brain contains 816,384 trainable parameters across 4 Transformer decoder blocks, 4 attention heads, an embedding dimension of 128, and a context window of 128 tokens."
    },

    # --- Transformer Architecture & Attention ---
    {
        "id": "transformer",
        "keywords": ["what is a transformer", "transformer architecture", "transformer model", "transformers in ai"],
        "response": "The Transformer is a deep learning architecture introduced in the 2017 paper 'Attention Is All You Need'. It processes sequence data in parallel using self-attention mechanisms without recurrent loops."
    },
    {
        "id": "attention",
        "keywords": ["what is attention", "attention mechanism", "self attention", "how attention works"],
        "response": "Attention allows tokens to focus dynamically on relevant context. Query and Key vectors compute dot products to determine relevance scores, which are normalized with Softmax and multiplied by Value vectors."
    },
    {
        "id": "multi_head_attention",
        "keywords": ["multi head attention", "multihead attention", "multiple attention heads"],
        "response": "Multi-Head Attention runs several attention mechanisms in parallel. Each head projects queries, keys, and values into different subspaces, allowing the model to focus on different aspects of context simultaneously."
    },
    {
        "id": "qkv",
        "keywords": ["query key value", "qkv", "what is query", "what is key", "what is value"],
        "response": "In Self-Attention: Query (Q) represents what a token is looking for, Key (K) represents what a token contains, and Value (V) is the actual content forwarded if Query and Key match."
    },
    {
        "id": "causal_mask",
        "keywords": ["causal mask", "causal masking", "autoregressive", "upper triangular mask"],
        "response": "A Causal Mask is an upper triangular matrix that prevents token position t from attending to future tokens (t+1). This guarantees that autoregressive next-token prediction relies strictly on past context."
    },
    {
        "id": "positional_encoding",
        "keywords": ["positional encoding", "positional embedding", "position embeddings"],
        "response": "Because Transformers process all tokens in parallel without recurrence, Positional Encoding adds unique vectors to token embeddings to encode the sequence order of words."
    },
    {
        "id": "residual_connections",
        "keywords": ["residual connection", "residual connections", "skip connection", "skip connections"],
        "response": "Residual connections add a layer's input directly to its output: x + f(x). This creates an uninterrupted gradient highway that solves the vanishing gradient problem in deep networks."
    },
    {
        "id": "layer_normalization",
        "keywords": ["layer normalization", "layernorm", "pre ln", "pre layer norm"],
        "response": "Layer Normalization standardizes activations across feature dimensions to have zero mean and unit variance. Pre-LN applies this before attention and feed-forward blocks to stabilize training."
    },
    {
        "id": "weight_tying",
        "keywords": ["weight tying", "tied weights", "weight sharing"],
        "response": "Weight tying shares the exact same weight matrix between the input token embedding table and the final output linear projection head, significantly reducing total parameter count."
    },
    {
        "id": "encoder_decoder",
        "keywords": ["encoder vs decoder", "encoder decoder", "difference between encoder and decoder"],
        "response": "An Encoder processes the entire sequence bidirectionally (like BERT), while a Decoder uses causal masking for autoregressive next-token prediction (like GPT and Tiny Brain)."
    },

    # --- Machine Learning & AI Core ---
    {
        "id": "what_is_ai",
        "keywords": ["what is ai", "define ai", "artificial intelligence", "explain ai"],
        "response": "Artificial Intelligence (AI) is the science of creating computational systems capable of performing tasks that normally require human cognition, such as language understanding, reasoning, and visual perception."
    },
    {
        "id": "what_is_ml",
        "keywords": ["what is machine learning", "what is ml", "define machine learning", "explain ml"],
        "response": "Machine Learning (ML) is a subset of AI where algorithms learn statistical patterns directly from data rather than following hand-coded rules, improving their performance with more experience."
    },
    {
        "id": "what_is_dl",
        "keywords": ["what is deep learning", "what is dl", "define deep learning", "deep neural network"],
        "response": "Deep Learning is a specialized branch of Machine Learning based on multi-layered artificial neural networks. The depth allows models to learn hierarchical representations from raw data."
    },
    {
        "id": "neural_network",
        "keywords": ["what is a neural network", "neural network", "neural networks", "artificial neural network"],
        "response": "An Artificial Neural Network is a computational graph inspired by biological neurons. It consists of layers of nodes with weights and biases that transform inputs through non-linear activation functions."
    },
    {
        "id": "overfitting",
        "keywords": ["overfitting", "what is overfitting", "how to prevent overfitting"],
        "response": "Overfitting happens when a model memorizes the training data including noise, performing well on training data but poorly on unseen test data. It is mitigated by dropout, weight decay, and regularization."
    },
    {
        "id": "underfitting",
        "keywords": ["underfitting", "what is underfitting"],
        "response": "Underfitting occurs when a model is too simple to capture the underlying relationships in the dataset, leading to poor accuracy on both training and test data."
    },
    {
        "id": "supervised_learning",
        "keywords": ["supervised learning", "what is supervised learning"],
        "response": "Supervised Learning trains models on labeled input-output pairs (X, Y). The model learns to map inputs to correct targets, such as classification and regression."
    },
    {
        "id": "unsupervised_learning",
        "keywords": ["unsupervised learning", "what is unsupervised learning", "clustering"],
        "response": "Unsupervised Learning trains models on unlabeled data. The algorithm discovers hidden patterns, groupings, or clusters without explicit ground-truth targets."
    },
    {
        "id": "reinforcement_learning",
        "keywords": ["reinforcement learning", "what is rl", "reward function"],
        "response": "Reinforcement Learning (RL) is an area where an autonomous agent learns to make optimal sequential decisions by taking actions in an environment to maximize cumulative numerical rewards."
    },
    {
        "id": "father_of_ai",
        "keywords": ["father of ai", "who is the father of ai", "who invented ai", "founder of ai"],
        "response": "John McCarthy coined the term 'Artificial Intelligence' in 1956 and is regarded as one of the founding fathers of AI, alongside Alan Turing, Marvin Minsky, and Herbert Simon."
    },
    {
        "id": "turing_test",
        "keywords": ["turing test", "what is turing test", "alan turing test"],
        "response": "The Turing Test, proposed by mathematician Alan Turing in 1950, evaluates whether a machine can exhibit intelligent conversational behavior indistinguishable from that of a human."
    },

    # --- Training, Optimization & Mathematics ---
    {
        "id": "loss_function",
        "keywords": ["what is loss", "loss function", "cross entropy", "cross-entropy loss"],
        "response": "Loss measures how far predicted probabilities are from true target tokens. Cross-Entropy Loss penalizes uncertain or incorrect predictions, driving optimization toward zero error."
    },
    {
        "id": "backpropagation",
        "keywords": ["backpropagation", "what is backpropagation", "backprop", "how backprop works"],
        "response": "Backpropagation calculates the gradients of the loss function with respect to every weight using calculus and the chain rule, enabling optimizers to update parameters."
    },
    {
        "id": "gradient_descent",
        "keywords": ["gradient descent", "what is gradient descent", "stochastic gradient descent"],
        "response": "Gradient Descent is an optimization algorithm that iteratively adjusts network weights in the opposite direction of the gradient of the loss function to minimize error."
    },
    {
        "id": "learning_rate",
        "keywords": ["learning rate", "what is learning rate", "what is lr"],
        "response": "Learning rate is a hyperparameter that dictates how large a step the optimizer takes during weight updates. Tiny Brain uses AdamW with cosine annealing decay."
    },
    {
        "id": "adamw",
        "keywords": ["adamw", "adam optimizer", "what is adamw"],
        "response": "AdamW is an optimization algorithm that combines adaptive gradient moments with decoupled weight decay, preventing weights from growing excessively large and stabilizing training."
    },
    {
        "id": "epoch",
        "keywords": ["what is an epoch", "epoch", "epochs in machine learning"],
        "response": "An epoch is one complete training cycle where the model has processed every sample in the training dataset once. Tiny Brain was trained for 30 epochs."
    },
    {
        "id": "batch_size",
        "keywords": ["batch size", "what is batch size"],
        "response": "Batch size is the number of training examples processed simultaneously in one forward and backward pass before parameter weights are updated."
    },
    {
        "id": "activation_function",
        "keywords": ["activation function", "relu", "gelu", "sigmoid", "softmax"],
        "response": "Activation functions introduce non-linearity into neural networks, enabling them to approximate complex mathematical functions. Common functions include ReLU, GELU, and Softmax."
    },
    {
        "id": "softmax",
        "keywords": ["what is softmax", "softmax function", "softmax formula"],
        "response": "Softmax transforms a vector of raw real-valued numbers (logits) into a valid probability distribution where all values are between 0 and 1 and sum to 1.0."
    },
    {
        "id": "tensor",
        "keywords": ["what is a tensor", "tensor in pytorch", "tensor math"],
        "response": "A tensor is a mathematical data structure representing multi-dimensional arrays of numbers: 0D is a scalar, 1D is a vector, 2D is a matrix, and 3D+ is a multi-dimensional tensor."
    },

    # --- Python, Tools & Frameworks ---
    {
        "id": "python",
        "keywords": ["what is python", "why python for ai", "python programming"],
        "response": "Python is a versatile, high-level programming language that has become the universal standard for AI and data science due to its clean syntax and powerful libraries like PyTorch and NumPy."
    },
    {
        "id": "pytorch",
        "keywords": ["what is pytorch", "why pytorch", "pytorch framework"],
        "response": "PyTorch is an open-source deep learning framework created by Meta AI. It features dynamic computational graphs (Autograd) and seamless tensor acceleration on CPU and GPU."
    },
    {
        "id": "pytorch_vs_tensorflow",
        "keywords": ["pytorch vs tensorflow", "tensorflow vs pytorch", "difference between pytorch and tensorflow"],
        "response": "PyTorch uses dynamic computational graphs (eager execution) which make debugging and research intuitive. TensorFlow traditionally focused on static graphs and enterprise deployment."
    },
    {
        "id": "numpy",
        "keywords": ["what is numpy", "numpy library", "numpy array"],
        "response": "NumPy is the core numerical computing library for Python, offering support for high-performance multi-dimensional arrays and mathematical operations."
    },
    {
        "id": "cuda_gpu",
        "keywords": ["what is cuda", "what is gpu", "gpu vs cpu for ai", "cuda acceleration"],
        "response": "GPUs contain thousands of small arithmetic cores designed for massive parallel computing. CUDA allows deep learning frameworks like PyTorch to run matrix multiplications orders of magnitude faster than CPUs."
    },
    {
        "id": "fastapi",
        "keywords": ["what is fastapi", "fastapi framework", "fastapi python"],
        "response": "FastAPI is a high-performance Python web framework for building APIs with automatic documentation (Swagger), type validation using Pydantic, and asynchronous concurrency."
    },
    {
        "id": "cloudflare",
        "keywords": ["what is cloudflare", "cloudflare workers", "cloudflare pages"],
        "response": "Cloudflare is a global cloud platform providing DDoS protection, CDN edge caching, and serverless edge execution via Cloudflare Workers and Pages."
    },

    # --- Student Guidance & Real-World AI ---
    {
        "id": "student_build_ai",
        "keywords": ["can a b.tech student build ai", "can a student build ai", "engineering student ai", "btech student build ai"],
        "response": "Yes, absolutely! Any engineering student can build their own language model using Python, PyTorch, and linear algebra without relying on paid APIs. Tiny Brain is living proof."
    },
    {
        "id": "how_to_learn_ai",
        "keywords": ["how to start learning ai", "ai roadmap", "how to learn ai", "roadmap for ai", "learn deep learning"],
        "response": "1) Master Python and NumPy. 2) Study Linear Algebra and Calculus. 3) Learn PyTorch fundamentals. 4) Code a Transformer from first principles. 5) Train small models and deploy them on free cloud platforms!"
    },
    {
        "id": "student_projects",
        "keywords": ["ai projects for students", "project ideas", "machine learning projects", "best ai projects"],
        "response": "Top AI projects for engineering students: 1) Train a Transformer language model from scratch (like Tiny Brain), 2) Build a local RAG question-answering system, 3) Image classifier with CNNs, 4) Deploy an AI model on Cloudflare and Render."
    },
    {
        "id": "why_no_paid_apis",
        "keywords": ["why no paid apis", "why build without apis", "no api wrappers", "zero paid apis"],
        "response": "Building AI without paid APIs gives you complete ownership of model weights, eliminates subscription costs, guarantees data privacy, and teaches you the actual mathematics behind intelligence."
    },
    {
        "id": "what_is_llm",
        "keywords": ["what is llm", "large language model", "what are llms", "large language models"],
        "response": "A Large Language Model (LLM) is a Transformer neural network trained on massive datasets using next-token prediction, enabling it to understand and generate human language."
    },
    {
        "id": "fine_tuning",
        "keywords": ["what is fine tuning", "fine-tuning", "fine tuning in ai"],
        "response": "Fine-tuning takes a pre-trained base model and continues training it on a smaller, task-specific dataset with a lower learning rate to adapt its knowledge to a specialized domain."
    },
    {
        "id": "prompt_engineering",
        "keywords": ["prompt engineering", "what is prompt engineering"],
        "response": "Prompt engineering is the art of structuring and optimizing text inputs to guide language models to produce accurate, high-quality, and contextually relevant responses."
    },
    {
        "id": "agi",
        "keywords": ["what is agi", "artificial general intelligence", "difference between ai and agi"],
        "response": "Artificial General Intelligence (AGI) is a theoretical form of AI that matches or exceeds human intellectual capabilities across all cognitive tasks, reasoning, and learning."
    }
]

def find_best_knowledge_response(query: str) -> Optional[str]:
    """
    Finds the most accurate response from the knowledge base using regex patterns,
    word-bounded phrase/keyword matching, and token-set overlap.
    """
    cleaned = normalize_text(query)
    if not cleaned:
        return None

    # 1. Regex pattern check (high priority for greetings and polite questions)
    for topic in TOPICS:
        for pattern in topic.get("patterns", []):
            if re.search(pattern, cleaned):
                return topic["response"]

    # 2. Whole-word / phrase match (prioritizing longer, more specific phrases first)
    all_candidates = []
    for topic in TOPICS:
        for kw in topic.get("keywords", []):
            kw_clean = normalize_text(kw)
            all_candidates.append((len(kw_clean), kw_clean, topic["response"]))

    # Sort candidates by phrase length descending (longest / most specific match first)
    all_candidates.sort(key=lambda x: x[0], reverse=True)

    for _, kw_clean, resp in all_candidates:
        pattern = r"\b" + re.escape(kw_clean) + r"\b"
        if re.search(pattern, cleaned):
            return resp

    # 3. Token-set overlap (Jaccard similarity on significant domain words)
    stop_words = {"what", "is", "the", "a", "an", "how", "do", "you", "tell", "me", "about", "can", "in", "of", "to", "for", "please", "explain", "query"}
    query_tokens = set(cleaned.split()) - stop_words
    if not query_tokens:
        return None

    best_score = 0.0
    best_response = None

    for topic in TOPICS:
        for kw in topic.get("keywords", []):
            kw_tokens = set(normalize_text(kw).split()) - stop_words
            if not kw_tokens:
                continue
            intersection = query_tokens.intersection(kw_tokens)
            # Require at least 2 matching words for multi-word phrases
            if len(kw_tokens) > 1 and len(intersection) < 2:
                continue
            score = len(intersection) / len(kw_tokens)
            if score > best_score and score >= 0.75:
                best_score = score
                best_response = topic["response"]

    return best_response
