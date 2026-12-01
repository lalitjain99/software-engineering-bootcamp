# Authentication fundamentals

## The problem

A protected API must know who is making a request before it can decide what that caller may do.

This creates two separate questions:

- Authentication: Who is this caller?
- Authorization: What is this caller allowed to do?

## Authentication

Authentication verifies an identity using evidence such as:

- username and password;
- API key;
- session cookie;
- access token;
- client certificate.

After successful authentication, the application establishes an identity such as a user ID, service account, or client application.

## Authorization

Authorization evaluates permissions after an identity has been established.

Examples:

- Can this user read order 123?
- Does this user have the administrator role?
- Does this token contain the required scope?
- Can this service access this tenant?

A valid identity does not automatically grant access to every resource.

## Protected-request flow

1. The client submits credentials.
2. The authentication system verifies them.
3. The system creates a session or issues a token.
4. The client sends that credential with later requests.
5. The API validates the credential.
6. The API extracts the caller identity and claims.
7. Authorization checks the requested action and resource.
8. The endpoint executes only when both checks succeed.

Example:

```http
GET /orders/123
Authorization: Bearer <access-token>
```

## HTTP outcomes

| Situation | Response |
|---|---:|
| No credentials supplied | `401 Unauthorized` |
| Invalid or expired credentials | `401 Unauthorized` |
| Valid identity but insufficient permission | `403 Forbidden` |
| Valid identity and permission | Continue processing |

### 401 Unauthorized

The request does not contain valid authentication credentials.

Examples:

- missing bearer token;
- invalid token signature;
- expired token;
- malformed API key.

### 403 Forbidden

The server understands the caller's identity, but that identity is not allowed to perform the operation.

Examples:

- normal user accessing an admin endpoint;
- user accessing another tenant's data;
- token missing the required scope.

## Core mental model

```text
Authentication:
  Is the credential valid?
  Who owns it?

Authorization:
  May this identity perform this action?
  May this identity access this specific resource?
```

## Security principles

- Use HTTPS for all credentials and authentication material.
- Never log passwords, tokens, API keys, private keys, or session identifiers.
- Apply authorization to the specific resource, not only to the endpoint.
- Use least privilege.
- Do not treat authentication as authorization.
