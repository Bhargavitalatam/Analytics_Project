## 📖 Detailed API Documentation
This document provides a comprehensive specification for the Resilient Analytics API.

## 🚀 Base URL
The API is containerized and accessible at: http://localhost:8000

## 🛠 Endpoints
1. Health Check
Ensures the API is online and the internal components are initialized.

-> URL: /health

-> Method: GET

-> Auth Required: No

-> Success Response:

-> Code: 200 OK

-> Content: { "status": "healthy" }

2. Ingest Metric
Accepts and stores time-series analytics data. This endpoint is protected by a Rate Limiter.

-> URL: /api/metrics

-> Method: POST

# Data Params (JSON):
{
  "timestamp": "2026-01-20T15:30:00Z",
  "value": 45.2,
  "type": "CPU_LOAD"
}
# Success Response:

-> Code: 201 CREATED

-> Content: { "message": "Metric received" }

# Error Responses:

-> Code: 400 BAD REQUEST (Invalid data types or missing fields)

-> Code: 429 TOO MANY REQUESTS (Rate limit exceeded)

-> Header: Retry-After: <seconds>

3. Get Analytics Summary
Retrieves aggregated stats. This endpoint utilizes Redis Caching and a Circuit Breaker for external data enrichment.

-> URL: /api/metrics/summary

-> Method: GET

# Query Params:

-> type=[string] (e.g., temp)

-> period=[string] (e.g., hourly)

# Success Response:

-> Code: 200 OK

# Content:
{
  "type": "temp",
  "period": "hourly",
  "average": 22.5,
  "count": 1,
  "external": {
    "external_status": "healthy",
    "data": 42
  },
  "source": "live"
}
Note: The source field will indicate "cache" if the data was served from Redis without re-calculation.

## 🚦 Status Codes & Rate Limiting
The API uses standard HTTP status codes:
Status Code                    Description
200                            Request succeeded.
201                            Resource created successfully.
429                            Rate limit hit. Check Retry-After header.
500                            Internal server error.

## 🧪 Interactive Documentation
For a live, interactive experience, start the service and visit:

Swagger UI: http://localhost:8000/docs

ReDoc: http://localhost:8000/redoc