# FastAPI ML Inference Microservice

A containerized REST API built with **FastAPI** and **Hugging Face Transformers** that serves real-time natural language processing (NLP) predictions with interactive OpenAPI/Swagger documentation.

## Tech Stack
* **Framework:** Python, FastAPI, Uvicorn
* **Machine Learning:** Hugging Face `transformers`, PyTorch / TensorFlow
* **Deployment & Tooling:** Docker, RESTful JSON APIs, Swagger UI

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root endpoint / service status |
| `POST` | `/predict` | Accepts text input and returns model inference results |
| `GET` | `/lab` | Health/status check returning `{"request": "GET"}` |
| `GET` | `/docs` | Interactive Swagger UI for testing endpoints |

## Local Setup & Usage

1. **Clone the repository**
   ```bash
   git clone https://github.com
   cd fastapi-ml-inference-api
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the FastAPI server**
   ```bash
   cd webapp
   uvicorn --host 0.0.0.0 main:app --reload
   ```

5. **Test the API**
   Open your browser to `http://localhost:8000/docs` to explore and test the endpoints interactively.
