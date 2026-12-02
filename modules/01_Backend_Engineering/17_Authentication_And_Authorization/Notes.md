# Topic 17 — Authentication and Authorization

Topic 17 is organized into focused notes so each concept can be studied from first principles without one oversized document.

## Notes map

1. [Authentication fundamentals](01_Authentication_Fundamentals.md)
   - Authentication versus authorization
   - Protected-request flow
   - `401` versus `403`
   - Core security principles

2. [Session-cookie authentication](02_Session_Cookie_Authentication.md)
   - Server-side sessions
   - Login, authenticated requests, and logout
   - Cookie security flags
   - Session storage and operational concerns

3. [Token authentication](03_Token_Authentication.md)
   - Access tokens and refresh tokens
   - Bearer-token behavior
   - Token validation and expiry
   - Secure storage, revocation, and common mistakes

4. [JWT authentication](04_JWT_Authentication.md)
   - JWT structure: header, payload, and signature
   - Standard and custom claims
   - Symmetric and asymmetric signing
   - Validation, key rotation, expiry, and revocation

5. [OAuth 2.0 and OpenID Connect](05_OAuth2_And_OpenID_Connect.md)
   - Delegated authorization and the main protocol actors
   - Authorization-code flow with PKCE
   - Access tokens versus ID tokens
   - Scopes, consent, state, nonce, and service-to-service authentication

6. [Certificate authentication and mutual TLS](06_Certificate_Authentication_And_mTLS.md)
   - Server-only TLS versus mTLS
   - Client certificates
   - Service identity and certificate lifecycle

7. Authorization models — planned
   - Roles, permissions, scopes, and ownership
   - RBAC and resource-level authorization

8. FastAPI implementation — planned
   - Authentication dependencies
   - Current-user resolution
   - Authorization checks in routes and services

9. Security and operations — planned
   - Secret storage
   - Rotation, revocation, monitoring, and incident response
   - Common production mistakes

## Core mental model

Authentication answers:

> Who is this caller?

Authorization answers:

> What is this authenticated caller allowed to do?

A valid identity does not automatically grant access to every resource.

## Common HTTP outcomes

| Situation | Response |
|---|---:|
| No credentials supplied | `401 Unauthorized` |
| Invalid or expired credentials | `401 Unauthorized` |
| Valid identity but insufficient permission | `403 Forbidden` |
| Valid identity and permission | Continue processing |

## Authentication mechanisms covered

| Mechanism | Where state is kept | Common use |
|---|---|---|
| Session cookie | Server-side session store | Browser applications |
| Access token | Client carries token; server validates it | APIs and distributed clients |
| Client certificate | Certificate and private key held by client service | Service-to-service mTLS |

The detailed notes will be added progressively as each part of the topic is studied.
