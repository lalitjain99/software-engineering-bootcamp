# OAuth 2.0 and OpenID Connect Hands-on

This exercise will build on the authentication concepts from the JWT lab.

## Goal

Understand the difference between:

- OAuth 2.0: delegated authorization to access a resource.
- OpenID Connect: authentication and identity built on top of OAuth 2.0.

## Exercise sequence

1. Create a small identity-provider simulation that can issue an authorization code.
2. Exchange the code for an access token.
3. Return an ID token containing identity claims.
4. Call a protected resource using the access token.
5. Validate the token and distinguish authentication from authorization.
6. Add tests for invalid clients, expired codes, missing scopes, and invalid tokens.

## Constraints

- Use local in-memory data first.
- Do not connect to a real Google, Microsoft, or GitHub identity provider yet.
- Keep authorization-code handling separate from JWT validation.
- Implement one file at a time and run tests after each step.

## First step

Before writing code, document the actors and request flow:

**User → Client application → Authorization server → Resource server**

Then identify which token is used for identity and which token is used to access the protected resource.
