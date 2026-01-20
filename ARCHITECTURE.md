## 🏛 Architecture Design & Decisions
This document outlines the architectural patterns and design decisions made to ensure the Resilient Analytics API is scalable, fault-tolerant, and performant.

## 🌉 System Overview
The application follows a Service-Oriented Architecture (SOA) approach within a FastAPI framework. It leverages Redis as a centralized state store to handle high-concurrency cross-cutting concerns like caching and rate limiting.

## 🛠 Design Patterns
1. Rate Limiting (Fixed Window)
-> Logic: Located in src/services/rate_limit_service.py.

-> Decision: Implemented using a Fixed Window counter in Redis. This uses atomic INCR and EXPIRE operations.

-> Trade-off: While a "Sliding Window" prevents bursts at the edge of time windows, the Fixed Window is significantly more performant and easier to scale across multiple API instances.

2. Read-Through Caching
-> Logic: Located in src/services/cache_service.py.

-> Decision: Implemented a Read-Through strategy for the /summary endpoint.

-> TTL Strategy: Data is cached for 60 seconds. This significantly reduces CPU load for repeated analytical queries while maintaining acceptable data freshness for a real-time dashboard.

3. Stateful Circuit Breaker
-> Logic: Located in src/services/circuit_breaker_service.py.

-> States:

-> CLOSED: Requests flow to the external service.

-> OPEN: After 3 failures, the circuit "trips." Requests are rejected immediately for 30 seconds to allow the external dependency to recover.

-> HALF-OPEN: After the timeout, one "test" request is allowed through.

-> Decision: This prevents Cascading Failures, ensuring that a slow or broken external service doesn't consume all API worker threads and crash the entire system.

## 🏗 Infrastructure & Tech Stack
1. FastAPI: Chosen for its native async/await support, which is critical for I/O-bound tasks (like Redis calls and external API requests).

2. Redis: Used as an in-memory data store for sub-millisecond latency. It acts as the shared "brain" for all resilience services.

3. Pydantic Settings: Used for strictly typed configuration management, ensuring the app fails fast if environment variables are missing.

4. Docker Compose: Used to ensure a "one-command" setup that guarantees the exact same environment for developers and evaluators.

## 📈 Future Scalability
To move this project from a prototype to a massive production system, we would:

1. Persistent Storage: Replace the in-memory metrics_db list with PostgreSQL or TimescaleDB.

2. Distributed Tracing: Implement OpenTelemetry to visualize the timing between the API, Redis, and the External Service.

3. Horizontal Scaling: Deploy behind a Load Balancer (like Nginx); since Redis handles the state, the API remains stateless.