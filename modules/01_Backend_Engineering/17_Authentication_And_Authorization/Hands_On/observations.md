# Topic 17 Hands-on Observations: JWT Authentication and Authorization

Answer each question in your own words based on the implementation.

## 1. Login and Token Creation

### Question 1

What happens when a user submits valid credentials to `POST /auth/login`?

**Answer:**

---

### Question 2

What happens when the username or password is incorrect?

**Answer:**

---

### Question 3

What information is stored in the JWT claims in this exercise?

**Answer:**

---

### Question 4

What is the purpose of the `access_token` and `token_type` fields in the login response?

**Answer:**

---

## 2. JWT Security and Validation

### Question 5

Why should `JWT_SECRET` be stored in an environment variable instead of directly in the source code?

**Answer:**

---

### Question 6

What does `jwt.decode()` validate when processing an access token?

**Answer:**

---

### Question 7

What happens if someone modifies the JWT payload without knowing the signing secret?

**Answer:**

---

### Question 8

What happens when the JWT's `exp` claim is in the past?

**Answer:**

---

### Question 9

Why is the same JWT secret and algorithm required during both token creation and token validation?

**Answer:**

---

## 3. FastAPI Authentication Dependency

### Question 10

How does `HTTPBearer` obtain the token from the request?

**Answer:**

---

### Question 11

What responsibilities does `get_current_claims()` perform?

**Answer:**

---

### Question 12

Why does `get_current_claims()` raise `401 Unauthorized` instead of returning `None` for an invalid token?

**Answer:**

---

### Question 13

Why is a reusable dependency better than duplicating token-validation logic in every protected endpoint?

**Answer:**

---

### Question 14

Why did we use a FastAPI dependency instead of middleware for this route-specific authentication?

**Answer:**

---

## 4. Authentication and Authorization

### Question 15

What is the difference between authentication and authorization?

**Answer:**

---

### Question 16

What is the difference between `401 Unauthorized` and `403 Forbidden`?

**Answer:**

---

### Question 17

Why does an authenticated customer receive `403 Forbidden` from `/admin`?

**Answer:**

---

### Question 18

What happens when a request calls `/profile` without an `Authorization` header?

**Answer:**

---

### Question 19

What happens when a request sends a malformed or expired token?

**Answer:**

---

## 5. Testing

### Question 20

What scenarios are covered by the authentication and authorization tests?

**Answer:**

---

### Question 21

Why should the tests obtain a token through `/auth/login` instead of hard-coding a token?

**Answer:**

---

### Question 22

Why is it useful to test both an admin user and a customer user against `/admin`?

**Answer:**

---

### Question 23

What limitation does this JWT implementation have regarding logout and token revocation?

**Answer:**

---

### Question 24

What additional production controls would you add before using this authentication design in a real application?

**Answer:**

---
