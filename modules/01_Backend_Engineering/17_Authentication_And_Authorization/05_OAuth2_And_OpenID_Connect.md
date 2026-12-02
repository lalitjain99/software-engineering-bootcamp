# OAuth 2.0 and OpenID Connect

## Why these protocols exist

A client may need to access a user's resources without receiving or storing the user's password.

OAuth 2.0 provides delegated authorization:

> What may this client access?

OpenID Connect (OIDC) adds an identity layer on top of OAuth 2.0:

> Who authenticated?

OAuth 2.0 is not, by itself, a user-login protocol. OIDC uses OAuth 2.0 flows and adds an ID token containing identity claims.

## Main actors

| Actor | Responsibility |
|---|---|
| Resource owner | User who owns the data |
| Client | Application requesting access |
| Authorization server | Authenticates the user and issues tokens |
| Resource server | API that protects the resource |

The authorization server and resource server may be separate services.

## Authorization-code flow with PKCE

This is the usual flow for browser and mobile applications.

1. The client creates a random `state` value and a PKCE code verifier.
2. The client redirects the user to the authorization server.
3. The authorization server authenticates the user and asks for consent.
4. The authorization server redirects back with a short-lived authorization code.
5. The client exchanges the code and PKCE verifier for tokens.
6. The client uses the access token to call the resource server.
7. The resource server validates the access token and applies authorization rules.

Simplified redirect:

```text
GET /authorize?
    client_id=web-app
    &response_type=code
    &redirect_uri=https://app.example/callback
    &scope=openid orders:read
    &state=random-state
    &code_challenge=...
```

The authorization code is not the access token. It is a short-lived, one-time value that must be exchanged at the token endpoint.

## Why PKCE matters

PKCE binds the authorization-code exchange to the client that started it.

- The client creates a secret code verifier.
- It sends only a derived code challenge during authorization.
- It sends the verifier when exchanging the code.
- The authorization server rejects the exchange if the verifier does not match.

This protects against an attacker intercepting the authorization code and trying to exchange it.

## Access token versus ID token

These tokens have different audiences and purposes:

| Token | Intended consumer | Purpose |
|---|---|---|
| Access token | Resource server/API | Authorizes API access |
| ID token | Client application | Describes the authenticated user |
| Refresh token | Authorization server | Obtains a new access token |

An API should not accept an ID token as an access token. The API should validate an access token whose audience is the API itself.

## Common OIDC claims

An ID token may contain:

```json
{
  "iss": "https://identity.example.com",
  "sub": "user-123",
  "aud": "web-app",
  "exp": 1796120000,
  "nonce": "login-nonce",
  "email": "user@example.com"
}
```

The client validates the issuer, audience, expiry, signature, and nonce before relying on the identity information.

## Service-to-service OAuth flow

When no user is involved, a service can use the client-credentials grant:

1. Service authenticates to the authorization server.
2. Authorization server issues an access token for the requested scope.
3. Service sends the token to the API.
4. API validates the token and authorizes the service identity.

This flow represents an application or workload, not an end user.

## Scopes and consent

A scope is a permission boundary such as:

```text
orders:read
orders:write
reports:generate
```

The client requests scopes, but the authorization server decides what can be granted. The API must enforce scopes; it must not assume that every requested scope was approved.

Use least privilege: request and grant only the permissions required for the operation.

## What the API validates

For an OAuth access token, the resource server normally validates:

1. Signature or trusted introspection response.
2. Issuer.
3. Audience for that API.
4. Expiry and not-before time.
5. Required scopes.
6. Subject or service identity.
7. Tenant and resource ownership where applicable.

A successful login at the identity provider does not automatically mean that every API call is allowed.

## State and nonce

- `state` protects the authorization response against request-forgery and login-CSRF. The client compares the returned value with the value stored before redirecting.
- `nonce` binds an OIDC ID token to the login request and helps detect replay or token substitution.

Both values should be unpredictable and validated.

## Refresh and logout

Access tokens are generally short-lived. Refresh tokens are sent only to the authorization server and should be stored more securely.

Logout may require:

- clearing the client's local session;
- revoking the refresh-token session;
- ending the identity-provider session;
- optionally using back-channel or front-channel logout.

Deleting a local token does not revoke a copy already stolen by an attacker.

## Common mistakes

- Treating OAuth 2.0 as an authentication protocol without OIDC.
- Sending the user's password to a client application.
- Skipping PKCE for public clients.
- Failing to validate `state` or `nonce`.
- Sending an ID token to an API instead of an access token.
- Skipping access-token audience validation.
- Granting broad scopes unnecessarily.
- Putting client secrets in browser or mobile code.
- Assuming logout immediately invalidates every access token.
