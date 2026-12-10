# Topic 17 Hands-on Observations: JWT Authentication and Authorization

Answer each question in your own words based on the implementation.

## 1. Login and Token Creation

### Question 1

What happens when a user submits valid credentials to `POST /auth/login`?

**Answer:**

Application calls create_access_token , which generates a access token
---

### Question 2

What happens when the username or password is incorrect?

**Answer:**
Application raise a HTTP exception with error code 401 and details as "Invalid username or password"
---

### Question 3

What information is stored in the JWT claims in this exercise?

**Answer:**
It mainly containes 3 information
1. Sub : who is trying to access
2. role: what is the user role
3. exp: expiration time
---

### Question 4

What is the purpose of the `access_token` and `token_type` fields in the login response?

**Answer:**
access_token is used to validate a user for any subsequet calls like /profile and /admin
token_type tells the scheme of the token
---

## 2. JWT Security and Validation

### Question 5

Why should `JWT_SECRET` be stored in an environment variable instead of directly in the source code?

**Answer:**
JWT_SECRET is a secret code, it should not be logged or stored inside repository. Instead it will be stored as environment variable for security purposes
---

### Question 6

What does `jwt.decode()` validate when processing an access token?

**Answer:**
access token mainly store 3 information.
1. user
2. user role
3. token expiration time

so while decoding it whether each of these values are correct.
---

### Question 7

What happens if someone modifies the JWT payload without knowing the signing secret?

**Answer:**
JWT fails to encode the token
---

### Question 8

What happens when the JWT's `exp` claim is in the past?

**Answer:**
application will raise HTTPException with code 403 and details as invalid or expired token
---

### Question 9

Why is the same JWT secret and algorithm required during both token creation and token validation?

**Answer:**
A JWT's signature is what makes it trustworthy, and the secret and algorithm are the two ingredients of that signature. If they differ between creation and validation, the signature can't be verified.

How it works

A JWT has three parts: header.payload.signature.

The header and payload are only Base64URL-encoded, not encrypted. Anyone can read them.
The signature is computed as HMAC-SHA256(base64(header) + "." + base64(payload), secret) (for HS256).

Why the secret must match

When you validate, the server recomputes the signature from the received header and payload using its own secret, then compares it to the signature in the token.

Same secret: the two signatures match, so the token is genuine and untampered.
Different secret: the recomputed signature differs, so validation fails with an "invalid signature" error.
---

## 3. FastAPI Authentication Dependency

### Question 10

How does `HTTPBearer` obtain the token from the request?

**Answer:**
It reads the header, verifies the Bearer scheme, and removes the prefix, returning the token as an HTTPAuthorizationCredentials object. If the header is missing or malformed, it raises an authentication error before the endpoint executes.


---

### Question 11

What responsibilities does `get_current_claims()` perform?

**Answer:**
It reads the hearder, verifies the Bearer scheme if not valid then raise the HTTPException
Extract the token checks if token is not None. Then decode the token and return validated claims

---

### Question 12

Why does `get_current_claims()` raise `401 Unauthorized` instead of returning `None` for an invalid token?

**Answer:**

401 Unauthorized means authentication failed because the token is missing, malformed, invalid, or expired. Returning None would leave the caller unauthenticated without a clear error and could allow protected behavior to continue. Raising 401 immediately stops the request and tells the client to provide a valid credential.
---

### Question 13

Why is a reusable dependency better than duplicating token-validation logic in every protected endpoint?

**Answer:**
A reusable dependency keeps authentication in one place, so every protected endpoint follows the same validation rules and error handling. It also reduces duplicated code, is easier to test and maintain, and prevents different endpoints from accidentally implementing authentication inconsistently.

---

### Question 14

Why did we use a FastAPI dependency instead of middleware for this route-specific authentication?

**Answer:**
We used a dependency because authentication is only needed for selected routes such as `/profile` and `/admin`. A dependency runs only when FastAPI resolves that route's parameters, while middleware would run for every request and could add unnecessary authentication work to public endpoints.

---

## 4. Authentication and Authorization

### Question 15

What is the difference between authentication and authorization?

**Answer:**
Authentication verifies who the caller is, for example by successfully validating a login or JWT. Authorization decides what that authenticated caller is allowed to do, such as whether their `role` permits access to `/admin`.

---

### Question 16

What is the difference between `401 Unauthorized` and `403 Forbidden`?

**Answer:**
A `401 Unauthorized` response means authentication failed or valid credentials were not supplied. A `403 Forbidden` response means the caller is authenticated, but is not allowed to perform the requested action or access the resource.

---

### Question 17

Why does an authenticated customer receive `403 Forbidden` from `/admin`?

**Answer:**
The customer's token is valid, so authentication succeeds and their identity and role are known. However, the `/admin` endpoint requires the `admin` role and rejects the customer role with `403 Forbidden` because the caller lacks permission.

---

### Question 18

What happens when a request calls `/profile` without an `Authorization` header?

**Answer:**
FastAPI passes no bearer credentials to `get_current_claims()`. The dependency raises `401 Unauthorized` with the detail `Missing Bearer token`, and the `/profile` endpoint does not execute.

---

### Question 19

What happens when a request sends a malformed or expired token?

**Answer:**
`decode_access_token()` fails validation and returns `None`. `get_current_claims()` then raises `401 Unauthorized` with the detail `Invalid or expired access token`, so the protected endpoint is not called.

---

## 5. Testing

### Question 20

What scenarios are covered by the authentication and authorization tests?

**Answer:**
The tests cover successful login, invalid login credentials, accessing `/profile` with a valid token, admin access with an admin user, rejection of a customer on `/admin`, missing authorization headers, malformed tokens, and expired tokens.

---

### Question 21

Why should the tests obtain a token through `/auth/login` instead of hard-coding a token?

**Answer:**
Obtaining a token through `/auth/login` tests the real login and token-generation flow and ensures the test uses a currently valid token. Hard-coded tokens may expire and would couple the tests to an implementation detail or a long-lived credential.

---

### Question 22

Why is it useful to test both an admin user and a customer user against `/admin`?

**Answer:**
Testing both roles verifies the positive and negative authorization paths. The admin should receive `200 OK`, while the customer should receive `403 Forbidden`, proving that authentication and role-based authorization are enforced correctly.

---

### Question 23

What limitation does this JWT implementation have regarding logout and token revocation?

**Answer:**
The implementation does not maintain a server-side list of revoked tokens or active sessions. An issued JWT remains usable until it expires, so logging out would not invalidate the token by itself and there is no way to revoke a stolen or compromised token immediately.

---

### Question 24

What additional production controls would you add before using this authentication design in a real application?

**Answer:**
I would use a securely managed secret or key, short access-token lifetimes, refresh tokens with secure storage, logout and token revocation, HTTPS, password hashing and stronger credential validation, rate limiting, CSRF or cookie protections where applicable, secure CORS settings, centralized logging and monitoring, and careful claim validation. The application should also support key rotation and avoid storing sensitive information in JWT claims.
