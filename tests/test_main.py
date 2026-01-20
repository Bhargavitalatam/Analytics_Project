import pytest
from httpx import AsyncClient
from src.main import app, redis_client
from src.config.config import settings

@pytest.fixture(autouse=True)
def flush_redis():
    # Ensure a clean state for every test
    redis_client.flushall()

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200

@pytest.mark.asyncio
async def test_ingestion_and_summary():
    # Temporarily disable failures for this test
    original_rate = settings.FAILURE_RATE
    settings.FAILURE_RATE = 0
    async with AsyncClient(app=app, base_url="http://test") as ac:
        payload = {"timestamp": "2026-01-20T10:00:00Z", "value": 100.5, "type": "temp"}
        await ac.post("/api/metrics", json=payload)
        response = await ac.get("/api/metrics/summary?type=temp&period=hourly")
    
    settings.FAILURE_RATE = original_rate
    assert response.status_code == 200
    assert response.json()["average"] == 100.5

@pytest.mark.asyncio
async def test_rate_limiting():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        payload = {"timestamp": "2026-01-20T10:00:00Z", "value": 1.0, "type": "test"}
        for _ in range(5):
            await ac.post("/api/metrics", json=payload)
        
        response = await ac.post("/api/metrics", json=payload)
        assert response.status_code == 429
        headers = {k.lower(): v for k, v in response.headers.items()}
        assert "retry-after" in headers
