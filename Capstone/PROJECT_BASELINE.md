# Capstone Baseline — Commerce Order Processing & Workflow Platform

> **Single project goal:** Build one evolving FastAPI system that starts as a clear modular monolith and gradually develops into a production-grade, event-driven platform suitable for system-design discussions.

The project will use a simple commerce domain—products, orders, inventory, payments, notifications, and reports—while the engineering problems remain the main focus.

## 🎯 Why This Project

This capstone gives us one continuous system in which we can practise:

- API design and HTTP behavior
- Application layering and dependency management
- Authentication and authorization
- PostgreSQL persistence and migrations
- Transactions and concurrent updates
- Idempotency, retries, and safe state transitions
- Background workers and durable queues
- Observability, reliability, and production operations
- System-design trade-offs and architecture evolution

We will not build every feature at once. Each milestone adds one important capability to the same system.

## 🧩 Product Scope

The platform will eventually support:

- Product catalog management
- Customer and administrator accounts
- Order creation and cancellation
- Inventory reservation
- Mock payment processing
- Notifications and webhooks
- Asynchronous report generation
- Job-status polling
- Audit history
- Operational dashboards and alerts

### Initial vertical slice

```text
Create product → Persist product → Retrieve product
```

Later slices will extend the same codebase rather than create disconnected exercises.

## 🏗️ Architecture Evolution

### Stage 1 — Layered modular monolith

```text
Client
  ↓
FastAPI router
  ↓
Application service
  ↓
Repository
  ↓
PostgreSQL
```

All modules run in one application process, but responsibilities are explicit:

- Router: HTTP contract
- Service: business use case
- Repository: persistence
- Database: durable state and constraints

### Stage 2 — Reliable business workflows

Add:

- Order state machine
- Inventory reservation
- Transaction boundaries
- Optimistic or pessimistic locking
- Idempotent order creation
- Mock payment integration
- Cancellation and compensation rules
- Audit records

### Stage 3 — Asynchronous processing

Add:

- Outbox events
- Durable queue or Pub/Sub
- Notification worker
- Report-generation worker
- Job-status endpoint
- Retry and backoff policies
- Dead-letter handling
- Duplicate-delivery protection
- Lease or visibility-timeout recovery

### Stage 4 — Production readiness

Add:

- Structured logs
- Correlation IDs
- Metrics and dashboards
- Distributed tracing
- Readiness and liveness probes
- SLOs and error budgets
- Rate limiting and load shedding
- Connection-pool and slow-query metrics
- Graceful shutdown
- Configuration and secret management

### Stage 5 — System-design evolution

Evaluate, with evidence, whether to extract components:

```text
API Gateway
   ↓
Catalog / Order / Inventory / Payment services
   ↓
Message broker
   ↓
Notification and Report workers
   ↓
Databases, cache, and object storage
```

We will discuss:

- Modular monolith versus microservices
- Service boundaries and ownership
- Database-per-service
- Event-driven communication
- Caching and invalidation
- Horizontal scaling
- Partitioning and consistency
- Failure isolation
- Capacity estimation
- Disaster recovery and rollback

> We will not begin with microservices. Components will be separated only when scale, ownership, deployment independence, or failure isolation justifies the additional complexity.

## 📚 Learning Coverage

| Area | Capstone application |
|---|---|
| HTTP and API design | Product, order, job, and admin endpoints |
| FastAPI architecture | Routers, services, repositories, dependencies |
| Authentication | Login, access tokens, protected endpoints |
| Authorization | Customer versus admin permissions |
| Persistence | PostgreSQL models, constraints, migrations |
| Transactions | Order creation and inventory reservation |
| Concurrency | Prevent overselling and stale updates |
| Idempotency | Safe order creation and payment retries |
| Async execution | Workers, queues, notifications, reports |
| Reliability | Timeouts, retries, DLQ, leases, backpressure |
| Observability | Logs, metrics, traces, health checks |
| System design | Scaling, service boundaries, capacity, trade-offs |

## 🛠️ Working Method

For every increment:

1. Define one small requirement.
2. Identify the concept needed.
3. Implement it yourself.
4. Add focused tests.
5. Review failure modes and security implications.
6. Record the design decision or observation.
7. Integrate it with the existing vertical slice.

The project should remain runnable after every milestone.

## 🚫 Explicit Non-Goals for the First Version

We will not initially build:

- A real payment gateway
- A production frontend
- Real warehouse integrations
- Multi-region deployment
- Kubernetes before the application behavior is stable
- Microservices without a demonstrated need
- Complex event sourcing
- A full search platform

These may be discussed later as system-design extensions.

## ✅ Definition of Done

A milestone is complete when:

- The behavior works locally.
- Focused tests pass.
- Failure paths are considered.
- The API contract is documented.
- Security and observability implications are reviewed.
- The design can be explained in an interview.
- The next milestone can build on it without rewriting the foundation.

## 🔗 Related Documents

- [Capstone README](README.md)
- [Backend Engineering modules](../modules/01_Backend_Engineering/)
- [Master Index](../MASTER_INDEX.md)
- [Progress Tracker](../Progress_Tracker.md)
