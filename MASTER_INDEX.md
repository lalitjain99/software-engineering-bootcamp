# Software Engineering Bootcamp — Master Index

> Core objective: develop Technical Lead-level judgment across backend design, system architecture, production delivery, and engineering leadership.

## Roadmap Constraints

- 5–8 hours per week
- Interview-ready target: 6–12 months
- Default plan: 36 weeks
- Python basics are not retaught unless the skills audit exposes a gap
- Topic depth is controlled by Tier A/B/C, not by a fixed document template
- Each lesson introduces one primary mental model
- Advanced terms are introduced only after the problem that requires them
- A topic is not automatically one week; Tier B refreshers may take only one short session
- Closed-book revision runs weekly, with a consolidation checkpoint after approximately three or four substantial topics

## Status Legend

- ⚪ Planned
- 🟡 In progress
- 🟢 Complete
- 🔁 Revisiting

## Phase 0 — Skills Audit and Setup (Week 0–1)

- 🟡 Complete [Skills_Audit.md](Skills_Audit.md)
- ⚪ Assign Tier A, B, or C incrementally
- ⚪ Establish the capstone baseline and development workflow
- ⚪ Record the first leadership-journal entry

The audit does not block a topic once a clear Tier A gap has been identified.

## Phase 1 — Backend Engineering Depth (Weeks 1–14)

The application grows step by step. Each topic starts from the previous design and introduces one new problem.

### Track 1A — Journey of an API Endpoint

1. 🟢 **[The simplest backend request](modules/01_Backend_Engineering/01_Request_Lifecycle/Notes.md)**
   - Client, server, host, port, request, route, Python function, and response
   - Notes, interview exercise, and hands-on exercise complete
2. 🟢 **[HTTP methods and their meaning](modules/01_Backend_Engineering/02_HTTP_Methods/Notes.md)**
   - `GET`, `POST`, `PUT`, `PATCH`, and `DELETE`
   - Safe operations, idempotent operations, and choosing the correct method
   - Notes, interview exercise, and hands-on exercise complete
3. 🟢 **[Sending input to an API](modules/01_Backend_Engineering/03_API_Input/Notes.md)**
   - Path parameters, query parameters, and request body
   - How to decide where each input belongs
   - Notes, chat interview, and hands-on exercise complete
4. 🟢 **[HTTP headers](modules/01_Backend_Engineering/04_HTTP_Headers/Notes.md)**
   - Request versus response headers
   - `Content-Type`, `Accept`, `Authorization`, correlation IDs, and custom headers
   - [Notes](modules/01_Backend_Engineering/04_HTTP_Headers/Notes.md), [interview guide](modules/01_Backend_Engineering/04_HTTP_Headers/Interview.md), and [hands-on exercise](modules/01_Backend_Engineering/04_HTTP_Headers/Hands_On/README.md) complete
5. 🟢 **[Status codes and error responses](modules/01_Backend_Engineering/05_Status_Codes_And_Errors/Notes.md)**
   - Success, client-error, and server-error families
   - Designing consistent error contracts
   - [Notes](modules/01_Backend_Engineering/05_Status_Codes_And_Errors/Notes.md), [interview guide](modules/01_Backend_Engineering/05_Status_Codes_And_Errors/Interview.md), and [hands-on exercise](modules/01_Backend_Engineering/05_Status_Codes_And_Errors/Hands_On/README.md) complete
6. 🟢 **[HTTP, HTTPS, and protocol foundations](modules/01_Backend_Engineering/06_HTTP_HTTPS_And_Protocols/Notes.md)**
   - The roles of IP, TCP, TLS, HTTP, and HTTPS
   - Why encryption changes HTTP into HTTPS
   - A gradual introduction to HTTP/1.1, HTTP/2, and HTTP/3
   - [Notes](modules/01_Backend_Engineering/06_HTTP_HTTPS_And_Protocols/Notes.md), [hands-on exercise](modules/01_Backend_Engineering/06_HTTP_HTTPS_And_Protocols/Hands_On/README.md), [observations](modules/01_Backend_Engineering/06_HTTP_HTTPS_And_Protocols/Hands_On/observations.md), and [interview guide](modules/01_Backend_Engineering/06_HTTP_HTTPS_And_Protocols/Interview.md) complete
7. 🟢 **[API styles and communication mechanisms](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Notes.md)**
   - REST, GraphQL, gRPC, WebSocket, Server-Sent Events, and webhooks
   - These are not all the same kind of protocol; compare the problems they solve
   - Choosing based on communication direction, latency, compatibility, and contract needs
   - Implementation-first sequence: webhook → SSE → WebSocket → GraphQL → gRPC
   - [Webhook micro-lab](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Hands_On/01_Webhook/README.md) complete
   - [SSE micro-lab](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Hands_On/02_SSE/README.md) complete
   - [WebSocket micro-lab](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Hands_On/03_WebSocket/README.md) complete
   - [GraphQL micro-lab](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Hands_On/04_GraphQL/README.md) complete
   - [gRPC micro-lab](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Hands_On/05_gRPC/README.md) complete
   - [Interview guide](modules/01_Backend_Engineering/07_API_Styles_And_Communication/Interview.md) complete

**Checkpoint:** trace an API request, explain its complete HTTP contract, and choose an appropriate communication mechanism without discussing internal application architecture yet.

### Track 1B — Growing the Application

8. 🟢 **[When one endpoint becomes too large](modules/01_Backend_Engineering/08_Application_Layers/Notes.md)**
   - Separate routing, business logic, and data access
   - First-principles notes ready
   - [Behaviour-preserving refactoring lab](modules/01_Backend_Engineering/08_Application_Layers/Hands_On/README.md) and [observations](modules/01_Backend_Engineering/08_Application_Layers/Hands_On/observations.md) complete
   - [Interview guide](modules/01_Backend_Engineering/08_Application_Layers/Interview.md) complete

**[Revision Checkpoint 01 — Topics 01–08](REVISION_AND_CONTINUOUS_PRACTICE.md)** is active before continuing.

9. 🟢 **[Persisting data](modules/01_Backend_Engineering/09_Persisting_Data/README.md)**
   - Why in-memory state is insufficient
   - Database persistence, repositories, constraints, and transaction basics
   - 🟢 [09.01 Database fundamentals](modules/01_Backend_Engineering/09_Persisting_Data/01_Database_Fundamentals/Notes.md) complete
   - 🟢 [09.02 Data modeling and SQL](modules/01_Backend_Engineering/09_Persisting_Data/02_Data_Modeling_And_SQL/Notes.md) complete
   - 🟢 [09.03 Database sessions and connection pools](modules/01_Backend_Engineering/09_Persisting_Data/03_Database_Sessions_And_Connection_Pools/Notes.md) complete
   - 🟢 [09.04 ORM and migrations](modules/01_Backend_Engineering/09_Persisting_Data/04_ORM_And_Migrations/Notes.md) complete
     - Notes, interview guide, hands-on lab, and observations complete
   - 🟢 [09.05 Transactions and concurrent updates](modules/01_Backend_Engineering/09_Persisting_Data/05_Transactions_And_Concurrent_Updates/Notes.md) complete
     - Notes, interview guide, hands-on lab, and observations complete
   - 🟢 [09.06 Query performance and optimization](modules/01_Backend_Engineering/09_Persisting_Data/06_Query_Performance_And_Optimization/Notes.md) complete
     - Notes, interview guide, hands-on lab, and observations complete
10. 🟢 **[When requests spend time waiting](modules/01_Backend_Engineering/10_Blocking_Synchronous_And_Asynchronous_Execution/Notes.md)**
    - Blocking, synchronous execution, and the motivation for asynchronous I/O
    - Notes, interview guide, hands-on lab, and observations complete
11. 🟢 **[Handling multiple tasks](modules/01_Backend_Engineering/11_Handling_Multiple_Tasks/Notes.md)**
    - Event loop, threads, processes, worker pools, queues, and workload choice
    - Notes, interview guide, hands-on lab, and observations complete
12. 🟢 **[When work cannot finish inside a request](modules/01_Backend_Engineering/12_Background_Workers_And_Queues/Notes.md)**
    - Background execution, workers, queues, job status, and durable handoff
    - Notes, interview guide, hands-on lab, observations, and consolidated flow complete
    - [Consolidated end-to-end flow](modules/01_Backend_Engineering/12_Background_Workers_And_Queues/Flow.md)
13. 🟢 **[When operations repeat or fail](modules/01_Backend_Engineering/13_Retries_Idempotency_And_Safe_State_Transitions/Notes.md)**
    - Retries, idempotency, and safe state transitions
    - [Interview guide](modules/01_Backend_Engineering/13_Retries_Idempotency_And_Safe_State_Transitions/Interview.md), [hands-on lab](modules/01_Backend_Engineering/13_Retries_Idempotency_And_Safe_State_Transitions/Hands_On/README.md), and [observations template](modules/01_Backend_Engineering/13_Retries_Idempotency_And_Safe_State_Transitions/Hands_On/observations.md) added
    - QA covered ambiguous outcomes, idempotency keys, atomic claims, leases, fencing tokens, retry policies, and failure containment
14. 🟢 **[When the application becomes slow or unreliable](modules/01_Backend_Engineering/14_Application_Reliability_And_Observability/Notes.md)**
    - Measurement, database diagnosis, resilience, and observability
    - [Interview guide](modules/01_Backend_Engineering/14_Application_Reliability_And_Observability/Interview.md) and [hands-on lab](modules/01_Backend_Engineering/14_Application_Reliability_And_Observability/Hands_On/README.md) created
    - Notes, interview guide, hands-on lab, and observations complete

### Track 1C — Production Backend Depth

15. 🟢 **[FastAPI architecture and dependency management](modules/01_Backend_Engineering/15_FastAPI_Architecture_And_Dependency_Management/Notes.md)**
    - Application structure, dependency graphs, resource lifetimes, testing overrides, and composition boundaries
    - Notes, interview guide, four-stage hands-on implementation, lifecycle verification, and observations complete
    - [Interview guide](modules/01_Backend_Engineering/15_FastAPI_Architecture_And_Dependency_Management/Interview.md), [hands-on lab](modules/01_Backend_Engineering/15_FastAPI_Architecture_And_Dependency_Management/Hands_On/README.md), and [observations](modules/01_Backend_Engineering/15_FastAPI_Architecture_And_Dependency_Management/Hands_On/observations.md)

16. 🟢 **[API versioning and compatibility](modules/01_Backend_Engineering/16_API_Versioning_And_Compatibility/Notes.md)**
    - Backward-compatible evolution, breaking changes, versioning strategies, deprecation, migration, and rolling schema compatibility
    - Stages 1–6 complete: versioned Product API, compatibility tests, deprecation signaling, expand, backfill, and contract validation
    - [Interview guide](modules/01_Backend_Engineering/16_API_Versioning_And_Compatibility/Interview.md), [hands-on lab](modules/01_Backend_Engineering/16_API_Versioning_And_Compatibility/Hands_On/README.md), and Stage 1–6 observations are complete


17. 🟡 **[Authentication and authorization](modules/01_Backend_Engineering/17_Authentication_And_Authorization/Notes.md)**
    - Authentication fundamentals, session cookies, access tokens, JWTs, and certificate authentication/mTLS
    - Focused notes are available for authentication fundamentals, session-cookie authentication, token authentication, JWT authentication, and certificate authentication/mTLS
    - [Interview guide](modules/01_Backend_Engineering/17_Authentication_And_Authorization/Interview.md) complete
    - [JWT hands-on lab](modules/01_Backend_Engineering/17_Authentication_And_Authorization/Hands_On/JWT/observations.md), implementation, tests, and reviewed observations complete
    - [OAuth/OIDC hands-on lab](modules/01_Backend_Engineering/17_Authentication_And_Authorization/Hands_On/OAuth/README.md) is next
    - Certificate-authentication hands-on work remains

After the foundations above, focused topics will deepen:

- FastAPI architecture and dependency management
- API versioning and compatibility
- Authentication and authorization
- Caching and messaging
- Testing strategy and code quality
- Application security
- Performance and reliability

**Phase output:** a production-quality FastAPI application and the ability to explain how each design decision emerged.

## Phase 2 — System Design (Weeks 15–24)

- Requirements clarification and capacity estimation
- Distributed-system foundations
- Scaling, data, caching, queues, and consistency
- High-level and low-level design practice
- Architecture Decision Records and trade-off communication

## Phase 3 — DevOps, Cloud, and Production (Weeks 25–32)

- Linux and networking foundations
- Docker and container security
- CI/CD and release strategies
- Kubernetes and GCP, with Azure mapping where useful
- Infrastructure as code
- Observability, SLOs, incident response, and rollback

## Phase 4 — Leadership and Interview Synthesis (Weeks 33–36)

- Technical decision and behavioral story bank
- Architecture reviews
- Estimation, prioritization, risk, and technical debt
- Mentoring and code-review standards
- Backend, system-design, production, and leadership mock interviews

## Deliverable Rules

### Tier A — Real gap

```text
Topic/
├── Notes.md
├── Interview.md          # Q&A plus Common Mistakes section
└── Hands_On/
    ├── README.md
    └── ... code
```

### Tier B — Rusty

```text
Topic/
├── CheatSheet.md
└── Common_Mistakes.md
```

### Tier C — Already solid

- One checklist tick in `Skills_Audit.md`
- No formal topic document
- Revisit only during interview review or when practice exposes a gap

## Weekly Operating Rhythm

| Activity | Weekly time |
|---|---:|
| Current core topic | 2.5–3.5 hours |
| Hands-on work or capstone evolution | 1–1.5 hours |
| Closed-book revision | 30–45 minutes |
| Light coding practice | 30–45 minutes |
| Leadership journal | 20–30 minutes |
| Planning and progress update | 10–20 minutes |
| **Total** | **Approximately 5–7.5 hours** |

## Revision Cadence

- Weekly: two closed-book explanations and one weak-area revisit
- After three or four substantial topics: one consolidation checkpoint
- End of each phase: mixed mock interview and capstone architecture review
- Current plan: [Revision and Continuous Practice](REVISION_AND_CONTINUOUS_PRACTICE.md)

Last updated: 2026-12-01
