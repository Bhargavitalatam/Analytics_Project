from fastapi import FastAPI, HTTPException, Query, Request, Response
from pydantic import BaseModel
from datetime import datetime
import os
import redis
import random

from src.services.rate_limit_service import RateLimiter
from src.services.cache_service import CacheService
from src.services.circuit_breaker_service import CircuitBreaker
from src.config.config import settings

app = FastAPI(title="Resilient Analytics API")

redis_client = redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, decode_responses=True)
rate_limiter = RateLimiter(redis_client, threshold=settings.RATE_LIMIT_THRESHOLD, window_seconds=settings.RATE_LIMIT_WINDOW)
cache_service = CacheService(redis_client, default_ttl=60)
circuit_breaker = CircuitBreaker(failure_threshold=settings.CB_FAILURE_THRESHOLD, reset_timeout=settings.CB_RESET_TIMEOUT)

metrics_db = []

class Metric(BaseModel):
    timestamp: datetime
    value: float
    type: str

async def fetch_external_data():
    # Only fail if FAILURE_RATE is set and random hits
    if settings.FAILURE_RATE > 0 and random.random() < settings.FAILURE_RATE:
        raise Exception("External Service Failure")
    return {"external_status": "healthy", "data": 42}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/metrics", status_code=201)
async def create_metric(metric: Metric, request: Request):
    client_ip = request.client.host
    if not await rate_limiter.allow_request(client_ip):
        retry_after = await rate_limiter.get_retry_after(client_ip)
        raise HTTPException(
            status_code=429, 
            detail="Too Many Requests", 
            headers={"retry-after": str(retry_after)} # Use lowercase to be safe
        )
    metrics_db.append(metric)
    return {"message": "Metric received"}

@app.get("/api/metrics/summary")
async def get_summary(type: str = Query(...), period: str = Query(...)):
    cache_key = f"{type}_{period}"
    cached = await cache_service.get_cached_summary(cache_key)
    if cached:
        return {**cached, "source": "cache"}

    # Circuit breaker handles the call
    try:
        external_info = await circuit_breaker.call(fetch_external_data)
    except Exception:
        external_info = {"status": "error", "message": "Service unavailable"}

    filtered = [m.value for m in metrics_db if m.type == type]
    avg = sum(filtered)/len(filtered) if filtered else 0
    summary = {
        "type": type, "period": period, "average": avg,
        "count": len(filtered), "external": external_info
    }
    await cache_service.set_cached_summary(cache_key, summary)
    return {**summary, "source": "live"}
