# Topic 07 — API Styles and Communication Mechanisms

This chapter is split into two logical parts so the mechanisms can be learned by interaction pattern rather than memorized as one large comparison.

## Part 1 — Resource APIs and Service Contracts

Read [01_Resource_APIs_And_Service_Contracts.md](01_Resource_APIs_And_Service_Contracts.md) first.

Topics covered:

- REST-style HTTP and resource representations
- GraphQL and client-selected data shapes
- gRPC, RPC methods, Protobuf contracts, and generated clients

## Part 2 — Persistent and Event-Driven Communication

Then read [02_Persistent_And_Event_Driven_Communication.md](02_Persistent_And_Event_Driven_Communication.md).

Topics covered:

- WebSocket for two-way persistent messaging
- Server-Sent Events for server-to-client streams
- Webhooks for server-to-server event callbacks
- Selection criteria, operational risks, and comparison

## Suggested Revision Order

1. Start with REST because it is the known HTTP baseline.
2. Compare GraphQL and gRPC as different ways to define resource queries or service contracts.
3. Study WebSocket, SSE, and webhooks by communication direction and connection lifetime.
4. Use the selection process to choose the simplest mechanism that satisfies the interaction.

The two files together form the complete Chapter 7 notes.
