# Topic 17 Interview Guide: Authentication and Authorization

This guide consolidates the reviewed JWT authentication and authorization questions from the hands-on exercise.

## 1. Login and token creation

### 1. What happens after valid credentials are submitted?

The application verifies the username and password, calls `create_access_token()`, signs a JWT, and returns it as `access_token` with `token_type: "bearer"`.

### 2. What happens after invalid credentials?

The login endpoint returns `401 Unauthorized` with an error such as `Invalid username or password`.

### 3. What claims are stored in this exercise?

- `sub`: the authenticated user's identity.
- `role`: the user's role, used later for authorization.
- `exp`: the token expiry time.

Claims are readable, not encrypted, so sensitive information should not be placed in them.

### 4. What do `access_token` and `token_type` mean?

`access_token` is the signed JWT sent on later protected requests. `token_type` tells the client to send it using the Bearer scheme:

`Authorization: Bearer <token>`

## 2. JWT security and validation

### 5. Why keep `JWT_SECRET` outside source code?

The secret is signing material. Keeping it in environment configuration or a secret manager prevents accidental repository exposure and allows separate secrets for development, testing, and production.

### 6. What does `jwt.decode()` validate?

It verifies the signature using the configured secret and algorithm and validates registered claims such as `exp`. It returns claims only when the token is authentic and unexpired. Decoding does not by itself decide whether a role may access an endpoint.

### 7. What happens if the payload is modified?

The payload remains readable because JWT is not encryption, but the modified payload no longer matches the signature. Signature verification fails during decoding, so the token is rejected.

### 8. What happens when `exp` is in the past?

The token is treated as expired. In this implementation, the authentication dependency returns `401 Unauthorized` with `Invalid or expired access token`.

### 9. Why must the secret and algorithm match?

For HS256, the issuer creates an HMAC signature from the header and payload using the secret. During validation, the server recomputes that signature. A different secret or algorithm produces a different signature and validation fails.

## 3. FastAPI authentication dependency

### 10. How does `HTTPBearer` obtain the token?

It reads the `Authorization` header, checks the Bearer scheme, and provides an `HTTPAuthorizationCredentials` object containing the scheme and token. This exercise uses `auto_error=False`, so missing credentials are handled by `get_current_claims()`.

### 11. What does `get_current_claims()` do?

It checks that credentials exist, verifies the Bearer scheme, extracts the token, calls the JWT decoder, and returns validated claims. Missing, malformed, invalid, or expired credentials produce `401 Unauthorized`.

### 12. Why raise 401 instead of returning `None`?

The dependency is the authentication boundary. Raising immediately prevents the protected endpoint from running without an authenticated identity and gives the client a clear response.

### 13. Why use a reusable dependency?

It centralizes validation, error handling, and token extraction. This prevents protected endpoints from drifting into inconsistent authentication behavior and makes the logic easier to test.

### 14. Why use a dependency instead of middleware?

Authentication is required only for selected routes such as `/profile` and `/admin`. A dependency runs when those routes are resolved, while middleware runs for every request. Middleware is more appropriate when authentication or request processing must apply globally.

## 4. Authentication and authorization

### 15. What is authentication versus authorization?

Authentication answers “Who are you?” by validating credentials. Authorization answers “What may you do?” by checking permissions, roles, scopes, or resource ownership.

### 16. What is the difference between 401 and 403?

- `401 Unauthorized`: authentication is missing or invalid.
- `403 Forbidden`: authentication succeeded, but the identity lacks permission.

### 17. Why does a customer receive 403 from `/admin`?

The customer's JWT is valid, so authentication succeeds. However, the endpoint requires the `admin` role, so authorization fails with `403 Forbidden`.

### 18. What happens without an Authorization header?

No Bearer credentials are passed to `get_current_claims()`. The dependency returns `401 Unauthorized`, and the protected endpoint does not execute.

### 19. What happens with a malformed or expired token?

JWT decoding returns no valid claims. The dependency raises `401 Unauthorized` with `Invalid or expired access token`.

## 5. Testing and production limitations

### 20. What scenarios should authentication tests cover?

At minimum: valid login, invalid login, valid profile access, admin authorization success, customer authorization failure, missing headers, malformed tokens, and expired tokens.

### 21. Why obtain tokens through `/auth/login) in tests?

It tests the real login and signing flow and avoids hard-coded tokens that can expire or become coupled to implementation details.

### 22. Why test both admin and customer users?

This verifies both authorization branches: an admin receives success, while an authenticated customer receives `403 Forbidden`.

### 23. What is the logout and revocation limitation of this JWT design?

The server does not track active or revoked tokens. A token remains usable until expiry, even if the user logs out or the token is stolen. Production systems may use short-lived access tokens, refresh-token rotation, revocation records, or token-version checks.

### 24. What production controls should be added?

Use a managed secret or asymmetric key, key rotation, HTTPS, password hashing, short access-token lifetimes, secure refresh-token storage, revocation controls, rate limiting, careful claim validation, secure CORS, appropriate CSRF protection for cookies, logging without token leakage, and monitoring.

## Key interview summary

JWT provides signed claims that a server can validate without storing every session. It does not provide encryption, immediate revocation, or authorization by itself. FastAPI dependencies are useful for route-specific authentication, while authorization remains an explicit application decision after the identity has been validated.
