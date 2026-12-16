import os
import re
import time
import logging
from fastapi import FastAPI, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("inference-api")

app = FastAPI(title="Hardened ML Inference API", version="1.0.0")

# Load model once at startup
generator = pipeline("text-generation", model="gpt2")

# API Key Security (defaults to a dev key if env var isn't set)
API_KEY = os.getenv("INFERENCE_API_KEY", "dev-secret-key-123")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key",
        )
    return api_key

# Input validation with strict bounds
class GenerateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    max_new_tokens: int = Field(default=35, ge=5, le=150)

# Lightweight guardrail check
BLOCKED_PATTERNS = [r"ignore previous instructions", r"system prompt", r"password\s*:"]

def check_guardrails(prompt: str):
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, prompt, re.IGNORECASE):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Input rejected by security guardrail.",
            )

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": generator is not None}

@app.post("/generate")
def predict(body: GenerateRequest, _: str = Security(verify_api_key)):
    check_guardrails(body.text)
    start_time = time.perf_counter()
    try:
        results = generator(
            body.text,
            max_new_tokens=body.max_new_tokens,
            num_return_sequences=1,
            pad_token_id=50256,
        )
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.info(f"Inference completed in {latency_ms}ms")
        return {"generated_text": results[0]["generated_text"], "latency_ms": latency_ms}
    except Exception as exc:
        logger.error(f"Inference error: {exc}")
        raise HTTPException(status_code=500, detail="Model inference failed.")