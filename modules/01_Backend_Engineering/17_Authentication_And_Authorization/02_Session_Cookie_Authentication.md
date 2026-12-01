# Session-cookie authentication

## The problem

A browser needs to prove its identity on every protected request without sending the user's password repeatedly.

A session-cookie design solves this by:

- keeping session state on the server;
- storing only an opaque session identifier in the browser.

## Login flow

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

1. Generates a cryptographically random session ID.
2. Stores the session server-side.
3. Sends the session ID as a cookie.

Example response:

```http
HTTP/1.1 200 OK
Set-Cookie: session_id=abc123; HttpOnly; Secure; SameSite=Lax; Max-Age=3600
```

The server-side session may contain:

```text
session_id: abc123
user_id: 42
expires_at: ...
```

The cookie should contain only the random identifier, never the password or sensitive user data.

## Authenticated request

The browser automatically sends the cookie to the matching site:

```http
GET /orders/123
Cookie: session_id=abc123
```

The API:

1. Reads the session ID.
2. Looks up the session.
3. Confirms it has not expired or been revoked.
4. Identifies user 42.
5. Performs authorization checks.
6. Processes the request if allowed.

## Logout

The server deletes or invalidates the server-side session and expires the browser cookie:

```http
Set-Cookie: session_id=; Max-Age=0; HttpOnly; Secure; SameSite=Lax
```

Deleting only the browser cookie is not sufficient if the server-side session remains valid.

## Cookie security flags

- `HttpOnly`: prevents JavaScript from reading the cookie.
- `Secure`: sends the cookie only over HTTPS.
- `SameSite`: reduces cross-site request forgery risk.
- `Max-Age` or `Expires`: limits session lifetime.
- `Path` and `Domain`: restrict where the browser sends the cookie.

## Operational considerations

- Store sessions in a shared store when multiple API instances serve traffic.
- Use an expiration time and remove expired sessions.
- Regenerate the session ID after login or privilege changes to reduce session-fixation risk.
- Consider CSRF protection because browsers automatically attach cookies.
- Never log the cookie value.
- Rotate or invalidate sessions after password changes or account compromise.

## Mental model

```text
Browser stores: session_id
Server stores: user identity, expiry, and session state
```
