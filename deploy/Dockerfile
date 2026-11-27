# Minimal Dockerfile for Hugging Face Spaces / Render free CPU tier
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY deploy/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy source code, model weights, and tokenizer vocabulary
COPY src /app/src
COPY checkpoints /app/checkpoints
COPY data/vocab.json /app/data/vocab.json
COPY deploy/app.py /app/deploy/app.py

EXPOSE 7860

# Run FastAPI server
CMD ["uvicorn", "deploy.app:app", "--host", "0.0.0.0", "--port", "7860"]
