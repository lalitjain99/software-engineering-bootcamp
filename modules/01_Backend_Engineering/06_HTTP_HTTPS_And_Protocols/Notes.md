# Topic 06 — HTTP, HTTPS, and Protocol Foundations

This chapter is split into two logical parts so the concepts can be revised progressively.

## Part 1 — Network and Transport Foundations

Read [01_Network_And_Transport_Foundations.md](01_Network_And_Transport_Foundations.md) first.

Topics covered:

- IP addresses and ports
- TCP connections and reliable byte delivery
- Sockets and connection reuse
- HTTP request and response structure
- HTTP as an application-layer protocol
- HTTP statelessness

## Part 2 — HTTPS and Production Request Paths

Then read [02_HTTPS_And_Production_Request_Paths.md](02_HTTPS_And_Production_Request_Paths.md).

Topics covered:

- Plain HTTP and TLS
- HTTPS request journey
- TLS termination
- HTTP/1.1, HTTP/2, and HTTP/3
- Forwarded headers and proxy trust
- Connection and request timeouts
- Layer-by-layer production diagnosis

## Suggested Revision Order

1. Understand how a request is addressed and transported.
2. Understand how HTTP gives the transported bytes meaning.
3. Add TLS and HTTPS protection.
4. Follow the request through load balancers and backend services.
5. Diagnose failures by identifying the first layer that failed.

The two files together form the complete Chapter 6 notes.
