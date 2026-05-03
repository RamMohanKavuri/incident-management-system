# Prompts and Plans Used

## Assignment
Engineering Challenge: Mission-Critical Incident Management System

## System Design Prompt
Design a resilient Incident Management System to monitor APIs, 
MCP Hosts, Distributed Caches, Async Queues, RDBMS, and NoSQL stores.

## Tech Stack Decisions
- FastAPI: Async-native Python framework
- PostgreSQL+TimescaleDB: Transactional source of truth
- MongoDB: High-volume raw signal storage
- Redis: Hot-path dashboard cache
- React+Vite: Responsive frontend
- Docker Compose: One-command deployment

## Implementation Plan
- Phase 1: Project scaffolding
- Phase 2: Backend config and models
- Phase 3: Buffer and rate limiter
- Phase 4: Debouncer and worker
- Phase 5: State and strategy patterns
- Phase 6: API routes
- Phase 7: React frontend
- Phase 8: Unit tests
- Phase 9: Simulation script
- Phase 10: Final launch