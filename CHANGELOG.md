# Changelog

All meaningful changes to the Software Engineering Bootcamp roadmap are recorded here.

## 2026-12-10

### Completed

- Topic 17 JWT hands-on implementation covering login, JWT claims, environment-managed signing secret, HS256 signing, expiry validation, Bearer authentication, reusable FastAPI dependencies, and role-based authorization.
- Topic 17 authentication tests covering valid and invalid login, protected profile access, admin/customer authorization, missing and malformed tokens, and expired tokens.
- Topic 17 hands-on observations reviewed and corrected.
- Added the consolidated [Topic 17 interview guide](modules/01_Backend_Engineering/17_Authentication_And_Authorization/Interview.md).
- Reorganized the hands-on work into `Hands_On/JWT/` and `Hands_On/OAuth/`.
- Added the OAuth/OIDC hands-on exercise outline.

### Next

- Continue Topic 17 with OAuth 2.0/OpenID Connect and certificate-authentication hands-on exercises.


## 2026-12-01

### In Progress

- Topic 17: Authentication and authorization.
- Added focused notes for authentication fundamentals, session-cookie authentication, token authentication, and certificate authentication/mTLS.
- Added JWT authentication notes covering token structure, claims, signing, validation, key rotation, expiry, revocation, and common mistakes.
- Split the topic notes into focused files so each authentication mechanism can be studied independently.

### Next

- Continue Topic 17 with JWT Q&A, hands-on implementation, interview guide, and observations.

## 2026-11-30

### Completed

- Topic 16 Stage 6: contract phase requiring `discount_percentage` in the v2 response schema.
- Stage 6 contract tests verifying that backfilled records validate successfully and pre-backfill records fail validation.
- Complete Topic 16 suite: 14 tests passed.
- Topic 16 hands-on observations updated through the expand, backfill, and contract phases.

### Next

- Begin the next planned backend topic or revision checkpoint.

## 2026-11-29

### Completed

- Topic 16 Stage 4: expand phase for the optional `discount_percentage` field, with v1 remaining unchanged.
- Topic 16 Stage 5: repository backfill for missing discount values, preservation of existing values, per-instance repository state, and idempotency tests.
- Topic 16 Stage 5 observations documenting the complete suite result: 12 tests passed.

### Next

- Begin Topic 16 Stage 6 contract phase: make `discount_percentage` required after backfill verification.

## 2026-11-18

### Completed

- Topic 16 Stage 2: API compatibility tests for v1 and v2 product endpoints, including shared-field preservation, v1 field omission, v2 field additions, and consistent 404 behavior.
- Topic 16 Stage 2 observations documenting the five passing tests and the compatibility contract.

### Completed

- Topic 16 Stage 3: v1 deprecation signaling with Deprecation, Sunset, and Link headers, including success and 404 responses.
- Topic 16 Stage 3 tests and observations documenting header behavior and v2 isolation.

### Next

- Continue Topic 16 with expand-and-contract migration behavior and API-version monitoring.

## 2026-11-12

### Completed

- Topic 15: FastAPI architecture and dependency management, including notes, interview guide, four-stage hands-on implementation, lifecycle verification, dependency override tests, and observations.

### Added

- Topic 16 first-principles notes on API versioning and compatibility.
- Topic 16 Stage 1 hands-on lab for versioned Product API routes, separate response schemas, shared service logic, and backward-compatible v1/v2 behavior.
- Topic 16 Stage 1 observations and detailed interview guide.
- Topic 16 QA covering additive changes, breaking changes, deprecation, partner migration, shared business rules, and expand-and-contract rollout.

### In Progress

- Topic 16 later hands-on stages for compatibility tests, deprecation headers, and version monitoring.

## 2026-11-06

### Added

- Topic 15 Stage 1 requirements-only hands-on lab for a small, testable Product API using routers, schemas, a service, an in-memory repository, and one `Depends` dependency.
- Topic 15 observations template; implementation is intentionally left to the learner.

## 2026-11-05

### In Progress

- Topic 15 first-principles notes on FastAPI architecture, dependency injection, dependency graphs, resource lifetimes, testing overrides, and application composition.

## 2026-11-05

### Completed

- Topic 14: application reliability and observability, including notes, interview guide, observability simulation, and reviewed observations.

### Next

- Continue with revision and capstone integration before moving to the next backend-depth topic.

## 2026-11-05

### In Progress

- Topic 14 first-principles notes on application reliability, observability, latency decomposition, health checks, SLOs, timeouts, and production diagnosis.
- Topic 14 consolidated interview guide and hands-on observability simulation created; observations remain pending.

## 2026-11-04

### Completed

- Topic 13: retries, idempotency, safe state transitions, leases, fencing tokens, retry budgets, and circuit breakers.
- Topic 13 consolidated interview guide, hands-on simulation, and reviewed observations.

### Next

- Topic 14: application reliability, observability, and production diagnosis.

## 2026-11-04

### Completed

- Topic 13 interview guide and hands-on lab for retries, idempotency, safe state transitions, leases, fencing tokens, retry budgets, and circuit breakers.

### Added

- Consolidated Topic 13 `Interview.md` from the reviewed chat Q&A.
- Topic 13 hands-on simulation for duplicate requests, idempotency replay, payload mismatch, lease reclaim, and stale-worker protection.

## 2026-11-02

### Added

- Topic 13 first-principles notes on transient and permanent failures, retry policy, backoff, jitter, idempotency keys, safe state transitions, and ambiguous external outcomes.


### Completed

- Topic 12: background execution, workers, queues, job status, durable handoff, hands-on lab, and reviewed observations.

## 2026-11-01

### Added

- Topic 12 consolidated Mermaid flow covering request acceptance, transactional outbox, queue publishing, worker claims, leases, retries, cancellation, idempotency, job status, and backpressure.


### Completed

- Topic 12 chat-based interview Q&A and consolidated interview guide created.

## 2026-10-27

### Added

- Topic 12 first-principles notes on request-time work, in-process background tasks, durable queues, workers, acknowledgement, redelivery, job status, and backpressure.

## 2026-10-27

### Completed

- Topic 11: handling multiple tasks, including notes, chat Q&A, interview guide, hands-on lab, and reviewed observations.

### Added

- Hands-on demonstrations of async I/O, bounded thread pools, process pools, in-process worker queues, and mixed execution models.
- Execution-model observations covering concurrency limits, process isolation, queue durability, and production trade-offs.

## 2026-10-23

### Completed

- Topic 10: blocking, synchronous, and asynchronous execution, including notes, interview guide, hands-on lab, and reviewed observations.

### Added

- Topic 11 notes on choosing between the event loop, async I/O, bounded threads, processes, and background worker queues.
- Topic 11 execution-model decision table and common mistakes.
- Updated the Master Index and Progress Tracker to begin Topic 11.


## 2026-10-19

### Added

- Topic 10 hands-on lab for coroutine lifecycle, blocking versus cooperative waiting, `asyncio.gather()`, and bounded concurrency with `asyncio.Semaphore`.


### Completed

- Topic 10 interview guide, compiled from the reviewed chat-based Q&A.


### In Progress

- Topic 10 notes: blocking, synchronous execution, and asynchronous I/O.


### Completed

- Topic 09.06: query performance and optimization, including notes, interview guide, hands-on lab, and observations.

### Added

- First-principles material on execution plans, indexes, sargability, projections, pagination, N+1 diagnosis, and production performance measurement.
- SQLite lab demonstrating query counts, query plans, composite indexes, projections, and offset versus keyset pagination.

## 2026-10-15

### Completed

- Topic 09.05: transactions and concurrent updates, including notes, interview guide, hands-on lab, and observations.

### Added

- Hands-on demonstrations of lost updates, rollback, atomic conditional updates, optimistic locking, lock ordering, and inventory invariants.
- Production-oriented observations for isolation levels, deadlocks, retries, transaction boundaries, and concurrency diagnosis.

## 2026-10-14

### Completed

- Topic 09.04: ORM and migrations, including notes, interview guide, hands-on lab, and observations.

### Added

- Topic 09.05 notes on transactions and concurrent updates.
- First-principles explanations of transactions, ACID, transaction boundaries, lost updates, atomic conditional updates, pessimistic locking, optimistic locking, isolation levels, concurrency anomalies, deadlocks, retries, external side effects, and concurrent testing.
- Example-based explanations of dirty reads, Read Committed, Repeatable Read, and Serializable isolation.
- Simplified comparison of lock contention, deadlocks, pessimistic locking, and optimistic locking.
- Resumable batch backfill guidance in the ORM and migrations notes.

## 2026-09-08

### Completed

- Topic 04 learning notes.

### Added

- Topic 04 notes on request and response headers.
- First-principles explanations of `Content-Type`, `Accept`, `Authorization`, correlation IDs, and custom headers.
- FastAPI examples for reading request headers and setting response headers.
- Topic 04 hands-on exercise for header inspection, correlation propagation, safe authorization handling, and response headers.

## 2026-09-07

### Completed

- Topic 03: sending input to an API, including notes, hands-on implementation, code review, and chat interview.

### Added

- Topic 03 `Interview.md`, built from the learner's answers and review feedback.
- Common mistakes covering input location, requiredness, validation, security, GET bodies, and optional path parameters.

## 2026-09-06

### Completed

- Topic 02: HTTP methods, including notes, hands-on CRUD exercise, and interview material.
- Topic 03 learning notes.
- Topic 03 hands-on API input exercise.

### Added

- Topic 03 notes on path parameters, query parameters, request bodies, FastAPI input inference, and input-placement decisions.
- Topic 03 hands-on exercise combining path, query, and validated body inputs.
- Chat-first interview workflow: answer and review each question before creating the final interview document.

## 2026-09-03

### Changed

- Personalized the roadmap for an engineer with close to 10 years of IT experience and 1–2 years of Python backend experience.
- Reordered the journey: backend depth → system design → DevOps/cloud/production → leadership and interviews.
- Replaced the uniform six-document topic structure with Tier A/B/C deliverables.
- Merged lecture and revision content into `Notes.md`.
- Folded common mistakes into `Interview.md` for Tier A topics.
- Set the operating constraint to 5–8 hours per week with a 6–12 month interview-readiness target.
- Finalized Tier A classifications for request lifecycle, FastAPI architecture, concurrency, and database engineering.
- Replaced the overly broad first lesson with an atomic client-request-route-response lesson.
- Split the backend foundation into eight progressive topics so later terminology is introduced only when needed.

### Added

- Skills audit using explain, decide, build, and operate evidence.
- Continuous leadership journal and light coding practice.
- An evolving production-grade FastAPI capstone.
- A 36-week default sequence and weekly time allocation.
- First Tier A learning notes: the simplest backend request.

## 2026-09-02

### Added

- Initialized the public repository.
- Added the initial project purpose, draft roadmap, progress tracker, and changelog.
