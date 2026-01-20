## Resilient Analytics API
A high-performance, fault-tolerant FastAPI backend designed for real-time analytics. This project demonstrates advanced system design patterns, including Redis Caching, Fixed-Window Rate Limiting, and a Stateful Circuit Breaker.

## 🚀 Features
1. Metric Ingestion: Specialized endpoint for receiving time-series data.

2. Intelligent Caching: Read-through caching using Redis to reduce computation for summary reports.

3. Rate Limiting: Protects the API from abuse using a Redis-backed fixed-window algorithm.

4. Circuit Breaker: Enhances fault tolerance by wrapping unstable external service calls, preventing cascading failures.

5. Containerized: Fully orchestrated using Docker and Docker Compose.

## 🛠️ Project Structure
.
├── src/
│   ├── main.py              # FastAPI Application & Routing
│   ├── config/              # Environment & Settings management
│   └── services/            # Logic for Rate Limiting, Caching, & Circuit Breaker
├── tests/                   # Integration tests using Pytest and HTTPX
├── Dockerfile               # App container definition
├── docker-compose.yml       # Infrastructure orchestration (App + Redis)
├── .env.example             # Configuration template
└── README.md                # Project documentation
## 🏗️ Setup & Installation
Prerequisites
-> Docker and Docker Compose installed.

Steps
1. Clone the repository:
git clone <your-repo-url>
cd analytics_project
2. Configure Environment:
cp .env.example .env
3. Build and Start:
docker-compose up --build -d
The API will be available at http://localhost:8000. You can view the Interactive Documentation (Swagger) at http://localhost:8000/docs.
## 🚦 API Documentation
1. Ingest Metric
-> URL: /api/metrics

-> Method: POST

-> Payload:
{
  "timestamp": "2026-01-20T10:00:00Z",
  "value": 23.5,
  "type": "temperature"
}
-> Response: 201 Created
2. Get Summary
-> URL: /api/metrics/summary?type=temperature&period=hourly

-> Method: GET

-> Features: Returns cached data if available; otherwise, calls the   circuit-breaker-protected external service.

## 🛡️ Resilience Patterns
# Caching (Redis)
Located in src/services/cache_service.py. It uses a Read-Through strategy. Summary results are stored with a configurable TTL (default 60s) to reduce load.

# Rate Limiting
Located in src/services/rate_limit_service.py. Implements a Fixed-Window algorithm. If a client exceeds the threshold (default 5 requests/min), the API returns a 429 Too Many Requests status along with a Retry-After header.

# Circuit Breaker
Located in src/services/circuit_breaker_service.py. It monitors the failure rate of external service calls.

-> Closed: Requests pass through normally.

-> Open: After 3 failures, it blocks calls for 30s to allow the external service to recover.

-> Half-Open: After the timeout, it allows a trial request to check service health.

## 🧪 Running Tests
The project includes automated integration tests to verify resilience logic.
-> docker-compose exec app pytest tests/test_main.py