# Token authentication

## The problem

A client needs to prove its identity on every API request, but the API should not require the client to send the user's password repeatedly.

Token authentication solves this by issuing a credential after successful authentication. The client presents that credential with later requests.

## Basic flow

1. The client submits credentials to an authentication service.
2. The authentication service verifies them.
3. The service issues an access token.
4. The client sends the access token with API requests.
5. The API validates the token.
6. The API identifies the caller and evaluates authorization.
7. The API returns the response only when the request is permitted.

Example:

```http
GET /orders/123
Authorization: Bearer eyJ...
```

The word `Bearer` means that whoever possesses the token can present it. Therefore, a bearer token must be protected like a password.

## Access tokens

An access token is a short-lived credential used to access protected resources.

It may contain or reference:

- the user or service identity;
- issuer;
- intended audience;
- expiry time;
- scopes;
- roles;
- tenant information.

The API should validate the token before trusting any of these values.

Typical properties:

- short lifetime;
- limited scope;
- sent with API requests;
- rejected after expiry;
- not used to obtain a new access token directly.

## Refresh tokens

A refresh token is a longer-lived credential used to obtain a new access token when the current access token expires.

```text
Short-lived access token -> used for API calls
Longer-lived refresh token -> used to obtain a new access token
```

Example flow:

1. Access token expires.
2. Client sends the refresh token to the authorization service.
3. Authorization service validates the refresh token.
4. A new access token is issued.
5. Client resumes API calls.

Refresh tokens should be more strongly protected than access tokens because they can create future access tokens.

## Why access tokens are short-lived

If an access token is stolen, a short expiry limits the period during which it can be abused.

Short-lived access tokens reduce exposure, but they do not replace:

- secure transport;
- secure client-side storage;
- token revocation;
- monitoring;
- least-privilege scopes.

## Token validation

An API should validate at least:

1. Signature or trusted token source.
2. Issuer.
3. Audience.
4. Expiry time.
5. Not-before time, if present.
6. Required scopes or roles.
7. Tenant or resource ownership where applicable.

Decoding a token is not the same as validating it. A client can decode an unsigned or tampered token, but the API must accept claims only after verification.

## Token storage

The storage choice depends on the client type.

### Browser applications

Avoid exposing long-lived tokens to JavaScript when possible. Secure, HttpOnly cookies can reduce token theft through browser scripts, but CSRF protection is then required because browsers attach cookies automatically.

### Mobile or desktop applications

Use the operating system's secure credential storage rather than plain files or ordinary preferences.

### Service-to-service clients

Store credentials in a secret manager, workload identity system, or certificate store. Do not hard-code tokens in source code or container images.

## Revocation and logout

Stateless access tokens are difficult to revoke immediately because the API can validate them without consulting a session store.

Common controls include:

- short access-token lifetimes;
- refresh-token revocation;
- refresh-token rotation;
- deny lists for exceptional emergency revocation;
- user or service credential rotation;
- checking token state at an identity gateway.

Logout should invalidate the refresh-token session. Simply deleting a token from the client does not invalidate a copy that an attacker may already possess.

## Common mistakes

- Sending tokens over HTTP instead of HTTPS.
- Logging the `Authorization` header.
- Using access tokens with unnecessarily long lifetimes.
- Accepting a token without checking issuer or audience.
- Treating decoded claims as trusted without signature validation.
- Storing long-lived tokens in browser local storage without considering script compromise.
- Giving every token broad permissions.
- Retrying a failed request with a token that has already expired.
