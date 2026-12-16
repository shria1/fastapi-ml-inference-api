# Hardened FastAPI ML Inference API

A production-oriented Python microservice that serves text-generation inference using Hugging Face Transformers (`gpt2`) behind a FastAPI REST interface, wrapped with authentication, prompt-injection guardrails, input bounds, latency telemetry, and automated testing.

## What This Project Does
Deploying raw machine learning models over HTTP exposes applications to unauthorized compute usage, denial-of-service payloads, and adversarial prompt injection. This service wraps a local `gpt2` text-generation pipeline inside a hardened API layer that validates, authenticates, and inspects every incoming request before running model inference.

### Request Lifecycle & Architecture
1. **Authentication (`X-API-Key`):** Incoming `POST /generate` requests are checked against an environment-configured secret (`INFERENCE_API_KEY`) via FastAPI's `APIKeyHeader` dependency. Unauthenticated calls fail fast with `HTTP 401`.
2. **Schema & Resource Validation:** Pydantic enforces strict payload limits (`text` between `1` and `500` characters; `max_new_tokens` bounded to `5–150`) to prevent oversized inputs from exhausting memory or hanging CPU/GPU workers.
3. **Pre-Inference Security Guardrails:** A regex inspection layer screens prompts for common prompt-injection and credential-leak patterns (e.g., instruction overrides or `system prompt` probing), blocking suspicious inputs with `HTTP 400` before inference occurs.
4. **Model Inference & Telemetry:** Validated requests run through the Hugging Face `text-generation` pipeline loaded at startup, returning both the generated text and measured execution latency (`latency_ms`) while logging performance metrics.
5. **Service Health Monitoring:** A lightweight `GET /health` endpoint reports service readiness and confirms the ML pipeline is loaded for container orchestrators or load balancers.

---

## Tech Stack
* **API & Validation:** Python, FastAPI, Pydantic, Uvicorn
* **ML Inference:** Hugging Face `transformers`, PyTorch (`gpt2`)
* **Security & Testing:** FastAPI `APIKeyHeader`, regex input filtering, `pytest`, `httpx` (`TestClient`)
* **Deployment:** Docker (`python:3.10-slim`)

---

## Project Structure
```text
fastapi-ml-inference-api/
├── webapp/
│   ├── __init__.py
│   └── main.py          # FastAPI app, auth, guardrails, and inference logic
├── tests/
│   └── test_main.py     # Pytest suite verifying health, 401 auth, and 400 guardrails
├── Dockerfile           # Container image definition
├── requirements.txt     # Pinned Python dependencies
└── README.md
```

---

## Quickstart (Local Setup)

1. **Clone the repository and activate a virtual environment:**
   ```bash
   git clone https://github.com
   cd fastapi-ml-inference-api
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Start the FastAPI server:**
   ```bash
   uvicorn webapp.main:app --reload
   ```
   Open `http://127.0.0` in your browser to explore the interactive Swagger UI.

---

## Example API Usage

### 1. Health Check
```bash
curl http://127.0.0
```
**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

### 2. Authenticated Text Generation
```bash
curl -X POST http://127.0.0 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-secret-key-123" \
  -d '{"text": "Zero-trust architecture in AI systems ensures", "max_new_tokens": 30}'
```

---

## Testing & Containerization

### Run Automated Tests
```bash
python -m pytest
```

### Build & Run with Docker
```bash
docker build -t fastapi-ml-inference-api .
docker run -p 8000:8000 -e INFERENCE_API_KEY="your-secret-key" fastapi-ml-inference-api
```
