# JWT authentication

## JWT is a token format

Token authentication describes how a client proves its identity using a token. A JSON Web Token (JWT) is one format for that token.

A JWT is self-contained: it carries claims that the API can inspect after verifying the token's signature.

## JWT structure

A JWT has three Base64URL-encoded parts separated by periods:

```text
header.payload.signature
```

Example shape:

```text
eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9
.
eyJzdWIiOiJ1c2VyLTEyMyIsImV4cCI6MTc5NjEyMDAwMH0
.
signature-value
```

### Header

The header describes the token:

```json
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "key-2026-01"
}
```

- `alg`: signing algorithm;
- `typ`: token type;
- `kid`: key identifier, useful when keys are rotated.

### Payload

The payload contains claims:

```json
{
  "sub": "user-123",
  "iss": "https://auth.example.com",
  "aud": "orders-api",
  "exp": 1796120000,
  "iat": 1796116400,
  "scope": "orders:read orders:write",
  "roles": ["customer"],
  "tenant_id": "tenant-45"
}
```

Common claims:

| Claim | Meaning |
|---|---|
| `sub` | Subject: user or service identity |
| `iss` | Issuer that created the token |
| `aud` | Intended API or service |
| `exp` | Expiration time |
| `iat` | Issued-at time |
| `nbf` | Not-valid-before time |
| `scope` | Allowed operations |

Custom claims such as `roles` and `tenant_id` can be added when the system needs them.

### Signature

The signature is created from the header and payload using a secret or private key.

It allows the API to detect:

- that a trusted issuer created the token;
- that the header or payload was not modified;
- which signing key was used.

A JWT payload is encoded, not automatically encrypted. Do not put passwords, private keys, payment details, or unnecessary sensitive data in it.

## How a JWT request works

```text
1. Client authenticates with the identity provider.
2. Identity provider creates and signs a JWT.
3. Client sends: Authorization: Bearer <jwt>
4. API verifies the signature and validates the claims.
5. API checks scopes, roles, and resource ownership.
6. API serves or rejects the request.
```

Decoding a JWT is not validation. Anyone can decode a JWT payload; the API must verify the signature and security claims before trusting it.

## Signing approaches

### Asymmetric signing

With algorithms such as RS256 or ES256:

- the identity provider signs with a private key;
- APIs verify with a public key;
- APIs do not need access to the signing secret.

This is usually preferred when many APIs need to validate tokens.

### Symmetric signing

With algorithms such as HS256:

- the issuer signs with a shared secret;
- every validating API needs that same secret.

This can be simpler for a small system, but distributing the shared secret increases the impact of a secret leak.

The accepted algorithm should be configured explicitly. An API should never accept an algorithm merely because the token declares it.

## Required validation

Before accepting a JWT, the API should validate:

1. Signature using a trusted key.
2. Allowed signing algorithm.
3. Issuer (`iss`).
4. Audience (`aud`).
5. Expiry (`exp`).
6. Not-before time (`nbf`), when present.
7. Required scopes or roles.
8. Tenant and resource ownership rules.

The API should reject missing, malformed, expired, incorrectly issued, or incorrectly targeted tokens with `401 Unauthorized`. A valid token without sufficient permission should result in `403 Forbidden`.

## Key rotation

Signing keys should be rotated periodically.

A `kid` in the JWT header helps the API select the correct public key from the issuer's trusted key set. During rotation, the issuer can publish both the old and new public keys temporarily so tokens already issued continue to validate until they expire.

## Expiry and revocation

JWT validation is usually stateless: the API can validate a token without looking up a session on every request. This improves scalability but makes immediate revocation difficult.

Common controls are:

- short-lived access tokens;
- refresh-token rotation and revocation;
- key rotation for emergency invalidation;
- a deny list for exceptional cases;
- checking user or service status for high-risk operations.

Deleting a token from the client does not invalidate a stolen copy. The issuer or API must use expiry, revocation, or key changes to limit that token.

## Common mistakes

- Treating Base64URL decoding as verification.
- Trusting the `sub`, `role`, or `tenant_id` claim before signature validation.
- Skipping issuer or audience validation.
- Accepting any algorithm from the token.
- Using very long access-token lifetimes.
- Putting sensitive data in the payload.
- Logging the full `Authorization` header or JWT.
- Giving tokens broader scopes than required.
- Assuming JWT logout immediately revokes all issued access tokens.
