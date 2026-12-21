# Topic 06B — HTTPS and Production Request Paths

> **Single learning goal:** Understand how TLS, proxies, HTTP versions, and production settings affect a request after the basic network foundations are in place.

## 🔓 Plain HTTP — HTTP Without TLS

When people say **plain HTTP**, they mean that HTTP messages are being exchanged without TLS protection.

For example:

```text
http://api.example.com/products/101
└── http scheme: no TLS protection
```

The HTTP message still has its normal method, path, headers, body, status code, and response. The problem is that the message is not encrypted or protected against modification while travelling across the network.

Conceptually, an observer able to inspect plain HTTP traffic could see or alter information such as:

- Request path and query string
- Headers
- Authorization tokens
- Request body
- Response body

Putting a token in the `Authorization` header gives it the correct HTTP location; it does not encrypt it.

This is why sensitive APIs require HTTPS.
---

## 🔐 TLS — Protect the Conversation

TLS creates a protected channel between the endpoints of that particular connection. When a load balancer terminates TLS, those endpoints may be the client and load balancer rather than the client and the FastAPI application.

During the TLS setup, the client and server establish cryptographic keys. The server normally presents a certificate, and the client verifies important facts such as:

- The certificate covers the requested hostname.
- The certificate is currently valid.
- It chains to a trusted certificate authority.

After the secure session is established, efficient session keys protect application data.

TLS provides three central properties:

| Property | Meaning |
|---|---|
| Confidentiality | Observers should not be able to read the protected content |
| Integrity | Undetected modification should be prevented |
| Server authentication | The client can verify the server identity represented by the certificate |

Client certificates can also authenticate clients, but most public APIs use other client-authentication mechanisms. Mutual TLS will be covered later when it becomes relevant.

---

## 🔒 HTTPS — HTTP Through a Protected Channel

HTTPS keeps HTTP semantics while protecting the exchange with TLS.

The following concepts remain HTTP concepts:

- Methods such as `GET` and `POST`
- Paths and query parameters
- Headers and bodies
- Status codes
- Content negotiation

HTTPS does not replace HTTP business semantics. It adds transport protection and authenticated server identity.

```text
HTTP/1.1 or HTTP/2 journey:

HTTP message
     ↓
TLS protection
     ↓
TCP delivery
     ↓
IP routing
```

When the server receives the data, these responsibilities are processed in the reverse direction until the web application receives a parsed HTTP request.

---

## 🛣️ A Complete HTTPS Request Journey

Suppose the client requests:

```text
https://api.example.com/products/101?include_reviews=true
```

A simplified journey is:

1. The client reads the URL:
   - Scheme: `https`
   - Host: `api.example.com`
   - Default port: `443`
   - Path: `/products/101`
   - Query: `include_reviews=true`
2. DNS resolves `api.example.com` to an IP address.
3. For HTTP/1.1 or HTTP/2, the client establishes a TCP connection to that IP and port.
4. The client and server perform the TLS setup and verify the server certificate.
5. The client sends the HTTP request through the protected channel.
6. A server, load balancer, or reverse proxy receives and parses the request.
7. The request reaches Uvicorn/FastAPI.
8. FastAPI matches the route, validates input, and executes the endpoint.
9. The HTTP response travels back through the protected connection.

FastAPI does not perform DNS resolution or IP routing. Those responsibilities exist before the request reaches the application.

---

## 👀 What HTTPS Protects—and What It Does Not

For an HTTPS request, the path, query, headers, and body are protected in transit after the secure connection is established.

However, HTTPS does not make everything invisible or safe.

Network observers can still commonly learn some connection metadata, such as:

- Destination IP address
- Destination port
- Approximate traffic timing and size

DNS resolution may also be observable unless a protected DNS mechanism is used.

HTTPS also does not automatically protect:

- URLs stored in browser history
- Query parameters written to application or proxy logs
- Data stored unencrypted in a database
- Secrets logged by application code
- Data after either endpoint is compromised
- Traffic after TLS terminates, unless the next internal hop is also protected

This explains why sensitive values still should not be placed in URLs even when HTTPS is used.

---

## 🏢 Where Does TLS End in Production?

A local development server may receive traffic directly:

```text
Client → Uvicorn/FastAPI
```

Production systems often place infrastructure in front:

```text
Client → Load balancer / API gateway → FastAPI service
              TLS may terminate here
```

**TLS termination** means that component decrypts the incoming HTTPS connection.

The next hop might use:

- HTTP inside a controlled network
- HTTPS again
- Mutual TLS inside a service mesh

The correct choice depends on the security model and infrastructure.

A Technical Lead must know:

- Which component owns the certificate
- Where TLS terminates
- Whether internal traffic is encrypted
- How certificates are renewed
- Which proxy headers the application is allowed to trust

A header such as `X-Forwarded-Proto: https` is only trustworthy when it comes from approved infrastructure.

---

## 🚀 HTTP/1.1, HTTP/2, and HTTP/3

HTTP semantics remain broadly consistent across versions. A `GET`, header, status code, and response body keep their meaning. The versions mainly change how messages are framed and transported.

| Version | Transport foundation | Main improvement | Important limitation |
|---|---|---|---|
| HTTP/1.1 | TCP | Persistent connections and a widely compatible message format | Parallel work often needs multiple connections; responses on one connection are constrained by ordering |
| HTTP/2 | TCP | Binary framing, header compression, and multiplexed streams on one connection | TCP packet loss can delay all streams sharing that connection |
| HTTP/3 | QUIC over UDP | Secure multiplexed streams without TCP-level blocking between independent streams | Requires HTTP/3/QUIC support across clients and infrastructure |

### HTTP/1.1

HTTP/1.1 can reuse a TCP connection rather than opening a new connection for every request. Clients often use multiple connections to perform work in parallel.

### HTTP/2

HTTP/2 uses binary frames and allows multiple HTTP streams to share one TCP connection. This reduces the need for many parallel TCP connections.

Because all streams share the same ordered TCP connection, packet loss can temporarily delay progress across the connection.

### HTTP/3

HTTP/3 maps HTTP semantics over QUIC. QUIC runs over UDP but implements secure, reliable transport behaviour itself. TLS 1.3 is integrated into QUIC.

QUIC supports independent streams, so loss affecting one stream does not require unrelated streams to wait for the same missing stream data.

Do not interpret “UDP” as meaning HTTP/3 is unreliable. QUIC builds the reliability and security HTTP/3 needs above UDP.

---

## ⚙️ What FastAPI Usually Sees

Your endpoint normally runs after Uvicorn has parsed the HTTP message and FastAPI has matched the route. The request body may still be read or decoded as part of framework processing:

```python
@app.get("/products/{product_id}")
def get_product(product_id: int):
    ...
```

By the time this function runs:

- Network packets have arrived.
- The transport has delivered data.
- TLS may have been processed.
- The HTTP server has parsed the HTTP message.
- FastAPI has matched the route and validated the path parameter.

This separation is useful during diagnosis:

| Symptom | Likely area |
|---|---|
| Hostname cannot be resolved | DNS |
| Connection refused on a port | No reachable service listening there |
| Certificate warning | TLS identity or certificate configuration |
| Request reaches server but path returns `404` | HTTP routing/application contract |
| Endpoint returns `422` | FastAPI/Pydantic input validation |

---

## 🧠 Technical Lead Perspective — One Production Example

Imagine this setup for our product API:

```text
Client ── HTTPS ──► Load balancer ── HTTPS ──► Uvicorn/FastAPI
```

There are **two separate connections**: client to load balancer, and load balancer to backend. The load balancer reads the incoming request, then sends it onward. Let us answer the review questions using this example.

### 1. Where does TLS terminate?

TLS *terminates* wherever an HTTPS connection is decrypted. In this example, the client’s TLS connection ends at the load balancer. The load balancer starts a **new** TLS connection to the backend, which ends at Uvicorn or another backend proxy.

Some deployments use HTTP for that second hop; others use HTTPS. The public URL saying `https://` tells us about the client-facing connection, **not automatically the backend hop**.

**What to check:** At which component is each TLS certificate configured? What protocol is used from the load balancer to the service?

### 2. Is traffic protected on every required hop?

For the example above, both hops use HTTPS, so both are protected in transit. With this alternative:

```text
Client ── HTTPS ──► Load balancer ── HTTP ──► Uvicorn/FastAPI
```

the first hop is protected; the second is not protected by TLS. Whether that meets requirements depends on the network and security policy. Do not infer end-to-end protection from the browser’s padlock alone.

**What to check:** List each hop and record whether it uses HTTP or HTTPS, including hops between internal services if any.

### 3. Who owns certificate issuance and renewal?

A certificate lets the client verify the name it connected to, such as `api.example.com`. It has an expiry date. The team responsible for the component **terminating TLS** needs a way to issue, install, monitor, and renew its certificate.

For example, a cloud platform team might manage the load balancer certificate, while an application or platform team manages certificates on the backend hop. The owner is an **operational decision**, not something HTTP or FastAPI decides automatically.

**What to check:** Who is responsible for each certificate, when does it expire, how is renewal performed, and who is alerted if renewal fails?

### 4. Which HTTP versions do the load balancer and clients support?

The HTTP version can differ across the two connections. For example, a client might use HTTP/2 with the load balancer while the load balancer uses HTTP/1.1 with Uvicorn. The load balancer translates between them while forwarding the request.

HTTP/3 requires support on the **client-facing side** to be used there. Supporting HTTP/3 at the edge does not mean the backend also speaks HTTP/3.

**What to check:** Which versions are enabled on the client-to-load-balancer hop and on the load-balancer-to-backend hop? Verify actual traffic rather than assuming both match.

### 5. Are sensitive headers and URLs redacted from logs?

Consider this request:

```http
GET /products?access_token=secret123 HTTP/1.1
Authorization: Bearer secret456
```

The request may be encrypted while travelling over HTTPS, but a load balancer or application can still write the decrypted **URL or headers into its logs**. Access tokens, passwords, session cookies, and sensitive query parameters should not be recorded in full.

Prefer sending tokens through the appropriate authentication mechanism, keep secrets out of URLs, and configure logging at **each component** to omit or redact sensitive values. Keep safe information such as the path template, status, duration, and correlation ID when useful.

**What to check:** Inspect sample load balancer, proxy, application, and tracing logs for exposed credentials or personal data.

### 6. Does the application trust forwarded headers only from known proxies?

After TLS ends at the load balancer, it may tell Uvicorn about the original request using headers such as:

```http
X-Forwarded-Proto: https
X-Forwarded-For: 203.0.113.10
```

These report the original scheme and client address. But a client can also **send a header with the same name**. If the backend trusts it from anyone, a client may falsely claim an HTTPS request or a different source IP.

Configure the server to accept proxy headers **only from trusted proxy addresses**, and make sure the network path and proxy handling support that trust boundary. Uvicorn exposes settings such as `--proxy-headers` and `--forwarded-allow-ips`.

**What to check:** Which proxies are trusted, can clients reach the backend directly, and does the proxy replace or sanitize incoming forwarded headers?

### 7. Are connection, request, and upstream timeouts defined?

These clocks measure **different waits**:

| Timeout | What it limits | Example |
|---|---|---|
| Connection timeout | Time spent establishing a connection to another component | Load balancer cannot connect to the backend |
| Idle connection timeout | Time an unused connection stays open for another request | In Uvicorn’s default settings, the keep-alive timeout is commonly 5 seconds; verify the configured value for the deployed version |
| Request/response deadline | How long a client or gateway is willing to wait for the operation or response | Client gives up while an endpoint is still working |
| Upstream response/read timeout | How long a proxy waits to receive data from its backend | Backend stops sending data and proxy times out |

These settings can exist on the client, load balancer, reverse proxy, and backend. A short gateway timeout can make a client see an error even while the FastAPI function continues running. The precise meaning of each setting depends on the component, so read that component’s documentation.

**What to check:** Draw the request path and record each component’s relevant timeout. Check that the chosen values fit the expected operation.

### 8. Can we locate the layer where a failure occurred?

Look for the **first step that did not succeed**:

| Observation | First place to investigate |
|---|---|
| Hostname does not resolve | DNS/name configuration |
| Connection refused or cannot connect | IP, port, firewall, listening server, or network path |
| Certificate validation fails | TLS certificate, hostname, trust, or expiry |
| Request gets an HTTP `404` | Routing/path or missing resource |
| FastAPI responds with `422` | Input validation |
| Request reaches the app and ends in `500` | Application code or a dependency used by it |
| Gateway times out before a backend response | Gateway timeout, backend availability, or slow work |

An HTTP `404` or `422` proves an HTTP response was received. A DNS failure or refused connection happens before FastAPI can return an HTTP status. Logs at each hop plus a correlation ID help connect observations to one request.

**At this stage:** Be able to describe the two connections, identify who handles each responsibility, and choose the first layer to inspect. We will practice configuring certificates, proxies, and timeouts in the production phase.
---

## ✅ Check Your Understanding

1. What does each word in **Hypertext Transfer Protocol** mean?
2. What are the four main parts of an HTTP request?
3. What are the four main parts of an HTTP response?
4. What does HTTP provide that TCP does not, and what does TCP provide that HTTP does not?
5. Why can one IP address host several services, and what role does a port play?
6. Does placing a token in an HTTP header encrypt it?
7. What three primary protections does TLS provide?
8. Why can TLS termination at a load balancer matter to backend security?
9. What changed from HTTP/1.1 to HTTP/2 and HTTP/3?
10. If a connection is refused before FastAPI logs anything, which layers would you inspect first?

---

## 🛑 Intentional Stop Point

This lesson does not yet cover:

- DNS caching and recursive resolution in depth
- Routers, subnets, NAT, and BGP
- TCP congestion-control algorithms
- Cryptographic mathematics
- Complete certificate-chain and revocation behaviour
- QUIC packet structure and connection migration
- Detailed reverse-proxy configuration
- Mutual TLS implementation

These will be introduced when system design, security, or production deployment creates the need.

## ➡️ Next Step

Observe DNS resolution, TCP connection details, TLS certificate verification, and HTTP request/response information with command-line tools. Then answer interview questions one at a time before creating `Interview.md`.

## 📚 References

- [RFC 9110 — HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- [RFC 9293 — Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 8446 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html)
- [RFC 9113 — HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.html)
- [RFC 9114 — HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html)
- [RFC 9000 — QUIC](https://www.rfc-editor.org/rfc/rfc9000.html)
- [Uvicorn Settings — proxy headers and keep-alive timeout](https://www.uvicorn.org/settings/)
- [NGINX Proxy Module — upstream connection and read timeouts](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)
- [OWASP Logging Cheat Sheet — protecting sensitive data in logs](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
