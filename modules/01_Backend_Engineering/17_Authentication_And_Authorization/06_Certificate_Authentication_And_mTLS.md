# Certificate authentication and mutual TLS

## The problem

Service-to-service calls need a strong way to identify the calling service. A shared password or API key can work, but it must be distributed, rotated, and protected.

Certificate authentication uses a certificate issued by a trusted Certificate Authority (CA).

## Server-only TLS versus mutual TLS

Normal HTTPS authenticates only the server:

```text
Client verifies server
```

Mutual TLS, or mTLS, authenticates both sides:

```text
Client verifies server
Server verifies client
```

## Example

Suppose `order-service` calls `payment-service`. The payment service trusts certificates issued by the company's internal CA.

```bash
curl https://payment.internal/charges \
  --cert order-service.crt \
  --key order-service.key \
  --cacert company-ca.crt
```

The private key stays on `order-service`; it is never sent directly in the request.

## Authentication flow

1. The payment service presents its server certificate.
2. The order service verifies the server certificate.
3. The payment service requests a client certificate.
4. The order service presents its client certificate.
5. The payment service verifies the issuer, expiry, revocation status, and identity.
6. The request is authenticated as `order-service`.
7. Authorization determines what that service may do.

The identity may come from the certificate Subject, Common Name, Subject Alternative Name (SAN), fingerprint, or a dedicated identity extension.

Example policy:

```text
order-service -> may create payment requests
reporting-service -> read-only access
```

## Production considerations

- Protect private keys carefully.
- Use a trusted internal or external CA.
- Renew certificates before expiry.
- Support revocation or rapid replacement.
- Restrict which CA certificates are trusted.
- Map certificate identities to explicit permissions.
- Monitor handshake failures and certificate expiry.
- Do not assume authentication alone grants authorization.

Certificate authentication is common for internal APIs, banking integrations, devices, VPNs, and service-to-service communication. It is more operationally complex than ordinary user login because certificates must be issued, renewed, stored, and revoked.
