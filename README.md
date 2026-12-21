ML Inference API (fastapi-ml-inference-api)

A production-minded NLP text-generation microservice built with FastAPI, PyTorch, and Hugging Face Transformers (gpt2). Designed with startup model caching, constant-time API key authentication, prompt-injection guardrails, concurrency throttling, and automated testing.

Key Features

• Startup Model Caching: Loads the Hugging Face gpt2 pipeline once at startup to eliminate cold-start model loading overhead on individual requests.
• Hardened Authentication: Protects inference endpoints with X-API-Key header validation using constant-time comparison (secrets.compare_digest) to mitigate timing attacks.
• Input Guardrails & Strict Bounds: Enforces payload constraints via Pydantic (1–500 input characters, 5–150 generated tokens) and screens prompts against regex-based prompt-injection and credential-leak patterns.
• Concurrency & Resource Protection: Uses a threading.Semaphore to cap simultaneous model executions, preventing CPU/memory thrashing under concurrent traffic.
• Observability & Health Checks: Exposes a /health readiness endpoint and logs per-request inference latency (latency_ms).
• Containerized & Tested: Includes a Dockerfile for portable deployment and a fast pytest suite using mocked model inference.

Project Structure

Show Code
Download diagram SVG

Quickstart (Local Setup)


1. Clone & Create a Virtual Environment

bash
git clone https://github.com/shria1/fastapi-ml-inference-api.git
cd fastapi-ml-inference-api

python3 -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
Use code with caution.

2. Configure Environment Variables (Optional)

If INFERENCE_API_KEY is not set, the service defaults to dev-secret-key-123 for local development:
bash
export INFERENCE_API_KEY="your-custom-secret-key"
Use code with caution.

3. Run the Server

bash
uvicorn webapp.main:app --host 0.0.0.0 --port 8000
Use code with caution.
Interactive API documentation is available at http://localhost:8000/docs.

API Reference


GET /health

Checks service readiness and confirms whether the model pipeline is loaded.
Response (200 OK):
json
{
  "status": "healthy",
  "model_loaded": true
}
Use code with caution.

POST /generate

Generates text from an input prompt. Requires a valid X-API-Key header.
Example Request:
bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-secret-key-123" \
  -d '{
    "text": "Machine learning deployment requires",
    "max_new_tokens": 35
  }'
Use code with caution.
Example Response (200 OK):
json
{
  "generated_text": "Machine learning deployment requires careful monitoring of latency, input validation, and resource limits...",
  "latency_ms": 412.35
}
Use code with caution.
Error Responses:
• 401 Unauthorized: Missing or invalid X-API-Key header.
• 400 Bad Request: Prompt rejected by security guardrails.
• 422 Unprocessable Entity: Input violates Pydantic length or token bounds.
• 500 Internal Server Error: Model inference failure.

Testing & Coverage

Run the test suite with pytest-cov (model calls are mocked so tests run in seconds without downloading weights):
bash
python -m pytest --cov=webapp --cov-report=term-missing
Use code with caution.

Benchmarking (Latency & Throughput)

With the server running in one terminal (uvicorn webapp.main:app --host 127.0.0.1 --port 8000), run the benchmark script in a second terminal to measure local p50/p95 latency and throughput:
bash
python benchmark.py
Use code with caution.

Metric	Value (Local CPU)	Notes
Test Coverage
	[XX]%	Measured via pytest --cov=webapp
p50 Latency
	[XXX] ms	35 generated tokens, concurrency = 2
p95 Latency
	[XXX] ms	35 generated tokens, concurrency = 2
Throughput
	[X.XX] req/s	Sustained requests per second

Benchmarking (Latency & Throughput)Export to Sheets

Docker Deployment

bash
docker build -t fastapi-ml-inference-api .
docker run -p 8000:8000 -e INFERENCE_API_KEY="prod-secret-key" fastapi-ml-inference-api
Use code with caution.
