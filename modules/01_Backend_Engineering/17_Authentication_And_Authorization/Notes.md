# Topic 17 — Authentication and Authorization

## Why this topic matters

A protected API must know who is making a request and whether that caller is allowed to perform the requested action.

Authentication and authorization are related, but they solve different problems.

## Authentication versus authorization

### Authentication

Authentication answers:

> Who is this caller?

It verifies an identity using evidence such as:

- a username and password;
- an API key;
- a session cookie;
- an access token;
- a certificate.

After successful authentication, the application establishes an identity, such as a user ID, service account, or client application.

### Authorization

Authorization answers:

> What is this authenticated caller allowed to do?

It evaluates policies such as:

- whether a user can read a particular order;
- whether a user has an administrator role;
- whether a token contains the required scope;
- whether a service can access a particular resource.

Authentication must normally happen before authorization because the application needs an identity before it can evaluate identity-based permissions.

## Typical protected-request flow

A client usually follows this sequence:

1. The client submits credentials to an authentication system.
2. The authentication system verifies the credentials.
3. The system creates a session or issues a token.
4. The client sends that credential with later API requests.
5. The API validates the credential.
6. The API extracts the caller identity and claims.
7. Authorization checks decide whether the requested operation is allowed.
8. The endpoint executes only when the checks succeed.

Example:

```http
GET /orders/123
Authorization: Bearer <access-token>
```

A validated token may identify:

- the subject or user ID;
- the token issuer;
- the intended audience;
- the expiry time;
- scopes or roles;
- the tenant or organization.

## HTTP outcomes

| Situation | Response |
|---|---:|
| No credentials supplied | `401 Unauthorized` |
| Credentials are invalid or expired | `401 Unauthorized` |
| Identity is valid but permission is insufficient | `403 Forbidden` |
| Identity and permission are valid | Continue processing |

### 401 Unauthorized

Despite its name, `401` means the request lacks valid authentication credentials. The client may authenticate and try again.

Examples:

- missing bearer token;
- invalid token signature;
- expired access token;
- malformed API key.

### 403 Forbidden

`403` means the server understood the caller's identity but the caller is not allowed to perform the operation.

Examples:

- a normal user accessing an admin-only endpoint;
- a user accessing another tenant's data;
- a token missing the required scope.

Sending `401` for authorization failures can incorrectly suggest that the client should log in again. Sending `403` for missing credentials hides the fact that authentication is required.

## Credentials and tokens

Credentials prove identity during authentication. They should not normally be sent with every business request.

After authentication, a system commonly gives the client one of these:

### Server-side session

The server stores session state. The client stores only an opaque session identifier, usually in a secure cookie.

```text
Client -> session ID -> API
API -> looks up session -> identifies user
```

### Client-carried token

The token contains or references claims about the identity. The client sends it with each request, commonly in the `Authorization` header.

```text
Client -> bearer token -> API
API -> validates token -> identifies user
```

Sessions and tokens are different state-management choices. They are not automatically more or less secure; their security depends on storage, expiry, transport, validation, and revocation design.

## Session-cookie authentication example

With session-cookie authentication, the server stores the session data and the browser stores only an opaque session identifier.

### Login

The client submits credentials:

```http
POST /login
Content-Type: application/json

{
  "email": "lalit@example.com",
  "password": "secret"
}
```

After verifying the password, the server:

1. Generates a random session ID.
2. Stores the session server-side.
3. Sends the session ID as a cookie.

Example response:

```http
HTTP/1.1 200 OK
Set-Cookie: session_id=abc123; HttpOnly; Secure; SameSite=Lax; Max-Age=3600
```

The server-side session might contain:

```text
session_id: abc123
user_id: 42
expires_at: ...
```

### Authenticated request

The browser automatically sends the cookie:

```http
GET /orders/123
Cookie: session_id=abc123
```

The API looks up the session, identifies user 42, checks authorization, and then processes the request.

### Logout

The server deletes the session and expires the cookie:

```http
Set-Cookie: session_id=; Max-Age=0; HttpOnly; Secure; SameSite=Lax
```

### Cookie security flags

- `HttpOnly`: JavaScript cannot read the cookie.
- `Secure`: the cookie is sent only over HTTPS.
- `SameSite`: helps reduce cross-site request forgery.
- `Max-Age` or `Expires`: limits the session lifetime.

The cookie should contain a random identifier, not a password or sensitive user data.

## Certificate authentication and mutual TLS

Certificate authentication is commonly used for service-to-service identity. A frequent form is mutual TLS, or mTLS.

Normal HTTPS authenticates only the server:

```text
Client verifies server
```

mTLS authenticates both sides:

```text
Client verifies server
Server verifies client
```

### Example

Suppose `order-service` calls `payment-service`. The payment service trusts certificates issued by the company's internal Certificate Authority.

```bash
curl https://payment.internal/charges \
  --cert order-service.crt \
  --key order-service.key \
  --cacert company-ca.crt
```

The private key remains on `order-service`; it is never sent directly.

### Certificate-authentication flow

1. The payment service presents its server certificate.
2. The order service verifies the server certificate.
3. The payment service requests a client certificate.
4. The order service presents its client certificate.
5. The payment service verifies the certificate issuer, expiry, revocation status, and service identity.
6. The request is authenticated as `order-service`.
7. Authorization determines what that service may do.

The service identity can come from the certificate Subject, Common Name, Subject Alternative Name, fingerprint, or a dedicated identity extension.

Example policy:

```text
order-service -> may create payment requests
reporting-service -> read-only access
```

Certificate authentication is useful for internal APIs, banking integrations, devices, VPNs, and service-to-service communication. It is operationally more complex for ordinary user login because certificates must be issued, renewed, stored, and revoked.

## Security principles

- Use HTTPS for credentials, tokens, and session cookies.
- Never log passwords, access tokens, API keys, private keys, or session identifiers.
- Keep access tokens short-lived.
- Validate token issuer, audience, signature, and expiry.
- Apply authorization checks to the requested resource, not only to the endpoint.
- Use least privilege: grant only the permissions required.
- Do not treat a valid identity as permission to access every resource.
- Avoid putting sensitive information in token payloads merely because the token is encoded.
- Use secure, HttpOnly, and appropriately scoped cookies for browser sessions.
- Protect client private keys and rotate certificates before expiry.

## Example mental model

```text
Authentication:
  Is the credential valid?
  Who owns it?

Authorization:
  May this identity perform this action?
  May this identity access this specific resource?
```

A user may be authenticated successfully but still receive `403 Forbidden` for an administrator operation.

## Topic progression

The remaining sections will cover:

1. Password authentication and secure password storage
2. Sessions versus access tokens
3. JWT structure and validation
4. OAuth2 and OpenID Connect
5. Access tokens, refresh tokens, scopes, and roles
6. API keys and service-to-service authentication
7. FastAPI authentication dependencies
8. Token expiry, revocation, rotation, and logout
9. Common authentication and authorization mistakes
