# Minimal Dockerfile for Hugging Face Spaces / Render free CPU tier
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 TRUST_PROXY=1 ALLOWED_ORIGINS="https://tiny-brain.working-ai.workers.dev,http://localhost:8000,http://127.0.0.1:8000"
# Install dependencies
COPY deploy/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
# Copy source code, model weights (best only), vocabulary, and the knowledge corpus
COPY src /app/src
COPY checkpoints/best_model.pt /app/checkpoints/best_model.pt
COPY data/vocab.json /app/data/vocab.json
COPY data/corpus /app/data/corpus
COPY deploy/app.py /app/deploy/app.py
EXPOSE 7860
# Run FastAPI server
CMD ["uvicorn", "deploy.app:app", "--host", "0.0.0.0", "--port", "7860"]
