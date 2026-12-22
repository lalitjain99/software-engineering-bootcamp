# Capstone — Commerce Order Processing & Workflow Platform

This is one evolving project for practising backend engineering through system design.

Start with the [project baseline](PROJECT_BASELINE.md), which defines the scope, architecture evolution, learning coverage, and implementation rules.

## Current direction

We begin with a layered FastAPI modular monolith and gradually add:

- PostgreSQL persistence
- Authentication and authorization
- Orders and inventory
- Transactions and concurrency control
- Idempotency and retries
- Background workers and durable queues
- Observability and production readiness
- System-design evolution

## Development principle

> Build the simplest working vertical slice first, then add complexity only when a real requirement justifies it.

The project should remain runnable, tested, and explainable after every milestone.
