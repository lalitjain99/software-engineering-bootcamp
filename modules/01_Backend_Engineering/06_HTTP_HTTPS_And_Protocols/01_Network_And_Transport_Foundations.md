# Topic 06A — Network and Transport Foundations

> **Single learning goal:** Understand which layer finds the server, carries the data, protects it, and gives the request meaning.

## 🌱 The Missing Part of the Journey

We already understand an HTTP request such as:

```http
GET /products/101 HTTP/1.1
Host: api.example.com
Accept: application/json
```

But how does that request travel from a client to a server on another machine?

Consider:

```text
https://api.example.com/products/101
```

Before FastAPI can match `/products/101`, several different technologies cooperate:

- A hostname must lead to an IP address.
- The operating system must find the listening service.
- Data must travel between the two machines.
- The conversation must be protected.
- The bytes must be understood as an HTTP request.

No single protocol performs all these jobs.

---

## 🧭 One Mental Model

```text
DNS   → Which IP address belongs to this hostname?
IP    → Which machine should receive the packets?
Port  → Which service on that machine should receive them?
TCP   → How are bytes delivered reliably and in order?
TLS   → How is the communication protected in transit?
HTTP  → What do the request and response mean?
```

This is a learning model, not a complete map of every network component. Its purpose is to keep the responsibilities separate.

For HTTP/3, QUIC replaces the TCP part and incorporates secure transport. We will reach that after understanding the traditional HTTP/1.1 and HTTP/2 journey.

---

## 🏠 IP Address — Find the Machine

An IP address identifies a network destination.

Examples:

```text
127.0.0.1       → this computer itself
192.168.1.20    → a private-network address
203.0.113.10    → example public address
```

When you use:

```text
api.example.com
```

DNS normally resolves that hostname to an IP address. DNS makes names convenient; IP provides the address used for network delivery.

An IP address alone does not identify which application should receive the traffic. The same machine can run a web server, database, SSH server, and many other services.

That is why we also need a port.

---

## 🚪 Port — Find the Service

A port identifies a transport endpoint. A server process binds a port so the operating system can deliver incoming traffic to it.

```text
127.0.0.1:8000
│         └── port
└──────────── IP address
```

The operating system uses the destination IP, transport protocol, and port to deliver incoming traffic to the appropriate listening socket.

Common conventions are:

| Scheme | Default port |
|---|:---:|
| `http` | `80` |
| `https` | `443` |

Therefore:

```text
https://api.example.com/products
```

normally implies port `443`.

But:

```text
https://api.example.com:8443/products
```

explicitly selects port `8443`.

A port number does not make traffic secure. Security depends on the protocol used on that port. A service could technically run HTTPS on `8443` or plain HTTP on another port.

---

## 📞 TCP — Create a Reliable Conversation

HTTP/1.1 and HTTP/2 commonly use TCP.

Think of TCP as a **reliable courier for bytes**. If a courier must deliver a ten-page document:

- The pages are numbered.
- The receiver confirms what arrived.
- A missing page is sent again.
- Pages that arrive out of order are rearranged.
- The complete document is delivered in the correct order.

TCP provides the same general behaviour for application data.

### Example: calling the local FastAPI server

When you request:

```text
http://127.0.0.1:8000/products/101
```

a simplified connection looks like:

```text
Client                              FastAPI server
127.0.0.1:53000                     127.0.0.1:8000
        │                                    │
        ├── Establish TCP connection ───────►│
        ├── Send HTTP request bytes ────────►│
        │◄── Send HTTP response bytes ───────┤
        └── Close or reuse connection ───────┘
```

Port `53000` represents an example temporary client port selected by the operating system. Uvicorn is listening on server port `8000`.

TCP provides an ordered, reliable byte stream between these endpoints. At a high level, it:

1. Establishes a connection.
2. Tracks the position of transmitted bytes.
3. Detects missing data.
4. Retransmits lost data.
5. Delivers bytes to the application in order.

### How TCP preserves order

Suppose the application sends:

```text
ABCDEFGHI
```

TCP might carry it in segments whose bytes begin at different sequence positions:

```text
ABC → starts at sequence position 1
DEF → starts at sequence position 4
GHI → starts at sequence position 7
```

The network might deliver them in this order:

```text
ABC → GHI → DEF
```

The receiving TCP:

1. Accepts `ABC` and expects the byte at position 4 next.
2. Receives `GHI`, recognizes that earlier bytes are missing, and keeps it in a receive buffer.
3. Uses acknowledgements to report which bytes have arrived and which position is expected next.
4. The receiver acknowledges the next byte it expects. The sender detects that `DEF` is missing from the acknowledgement pattern or a timeout and retransmits it.
5. Reconstructs `ABCDEFGHI`.
6. Delivers the ordered byte stream to the HTTP layer.

Sequence numbers identify byte positions, the receive buffer holds out-of-order data, acknowledgements report progress, and retransmission recovers missing data.

Reliability does not mean the API operation succeeds. TCP can deliver a request perfectly while FastAPI returns `404`, `422`, or `500`. Those are HTTP or application outcomes.

### HTTP gives the delivered bytes meaning

TCP does **not** understand:

- `GET` or `POST`
- Paths
- Headers
- JSON
- Status codes

It only transports bytes. HTTP defines how two applications express and interpret requests and responses.

```text
Client application
        ↓ creates an HTTP request
HTTP
        ↓ represents the message as bytes
TCP
        ↓ transports the bytes reliably and in order
IP
        ↓ routes them to the destination machine
TCP
        ↓ reconstructs the ordered byte stream
HTTP
        ↓ interprets the method, path, headers, and body
Server application
```

A useful analogy is:

```text
HTTP = language and letter format
TCP  = reliable courier
IP   = destination address
Port = receiving department
```

TCP is not a separate middleman application. It is a transport protocol implemented by the networking systems at both endpoints.

### The trade-off: waiting for missing data

If a TCP segment is missing, later bytes may already have arrived, but TCP cannot give the application an incomplete ordered stream. It waits for the missing bytes to be recovered.

This is called **head-of-line blocking**. It becomes important when comparing HTTP/2 over TCP with HTTP/3 over QUIC.


---

## 🔌 Socket — The Application's Network Endpoint

A **socket** is an operating-system-managed communication endpoint. An application uses it to send and receive bytes over a network connection.

A port and a socket are related, but they are not the same:

| Concept | Meaning |
|---|---|
| Port | A number used to locate a network service on a machine |
| Socket | The operating-system object an application uses to communicate |
| TCP connection | The communication relationship between a client socket and a server socket |

A useful analogy is:

```text
IP address = building address
Port       = department number
Socket     = telephone used by that department
TCP        = reliable telephone service
HTTP       = language and conversation rules
```

### Listening socket and connected sockets

When Uvicorn starts on `127.0.0.1:8000`, it asks the operating system to create a **listening socket** for that address and port. Its job is to wait for new connection attempts.

Suppose two clients connect:

```text
Client A: 127.0.0.1:53000 ──┐
                             ├── Server: 127.0.0.1:8000
Client B: 127.0.0.1:53001 ──┘
```

The server keeps its listening socket and the operating system creates a separate **connected socket** for each accepted client connection. The server port can remain `8000` for both because each TCP connection is identified by the combination of:

- Client IP address
- Client port
- Server IP address
- Server port

The client ports above are temporary example ports selected by the operating system.

At a low level, socket operations resemble:

```text
connect → send → receive → close
```

Most application code does not call these operations directly.

### Does a TCP connection exist when no request is being sent?

There are two different situations:

1. **No connection has been initiated:** no TCP connection exists merely because two applications are running.
2. **A request already used a connection:** the connection may remain open but idle so another HTTP request can reuse it.

An idle keep-alive connection is an already-established TCP connection that remains available for another HTTP request. It still consumes socket, memory, and connection-state resources at both endpoints, so clients, servers, load balancers, and proxies apply idle-timeout and connection-limit policies. Either side may eventually close it.

Do not confuse HTTP connection reuse with **TCP keepalive**:

- **HTTP keep-alive** keeps an established connection available for another HTTP request.
- **TCP keepalive** is an optional operating-system mechanism that sends low-level probes to detect whether the peer is still reachable.

They solve different problems.

### Can every request create its own TCP connection?

Yes. A client can create a connection, send one request, receive one response, and close the connection.

However, repeating that for every request adds work:

- A TCP connection must be established.
- HTTPS also requires TLS setup.
- Both endpoints allocate socket, buffer, and connection state.
- The extra round trips increase latency.

For repeated requests, clients usually maintain a **connection pool**: a collection of reusable connections that can serve multiple requests.

```text
Request 1 ─┐
Request 2 ─┼── HTTP client connection pool ── reusable connections
Request 3 ─┘
```

Connection pooling provides:

- Lower latency by avoiding repeated TCP/TLS handshakes.
- Less socket, buffer, and connection-state churn.
- A controlled limit on how many connections are active at once.

Connection reuse is an optimization, not a guarantee. A new connection may still be required when:

- No reusable connection exists.
- The previous connection was closed.
- An idle timeout expired.
- The destination or connection settings differ.

If all pooled connections are busy, a new request may wait for one to become available or fail according to the client's pool timeout policy.
### Why did we not write TCP connection code?

The networking work is divided across layers:

| Component | Main responsibility |
|---|---|
| Browser, Postman, or HTTP library | Builds HTTP messages and manages connections or a connection pool |
| Operating system TCP stack | Creates sockets; performs the TCP handshake; tracks sequence numbers, acknowledgements, retransmission, and buffers |
| Uvicorn | Opens the listening socket, accepts connections, and parses HTTP messages |
| FastAPI | Matches routes, validates API inputs, runs endpoint logic, and creates application responses |

For example:

```python
import httpx

with httpx.Client(base_url="http://127.0.0.1:8000") as client:
    first_response = client.get("/products/101")
    second_response = client.get("/products/102")
```

You write HTTP-level code. HTTPX and the operating system handle the sockets and TCP details. Keeping one client open also gives HTTPX an opportunity to reuse its connection pool.

On the server side, you write:

```python
@app.get("/products/{product_id}")
def get_product(product_id: int):
    ...
```

Uvicorn and the operating system handle the socket and connection work before FastAPI executes this function.

This abstraction is valuable: backend engineers normally work at the HTTP and application layers, but understanding the hidden connection layer helps diagnose refused connections, timeouts, exhausted connection pools, and unexpectedly high latency.

---

## 🌐 HTTP — The Language of the Web

**HTTP** stands for **Hypertext Transfer Protocol**.

Let us break down the name:

| Word | Meaning |
|---|---|
| Hypertext | Originally, documents containing links to other documents |
| Transfer | Information is exchanged between applications |
| Protocol | An agreed set of rules for how messages are structured and understood |

HTTP was originally created for retrieving linked web documents. Today it is used for much more, including:

- HTML pages
- Images and videos
- JSON APIs
- File downloads
- Requests between microservices

Therefore, HTTP is not limited to transferring text. The name reflects its origin on the web.

### What problem does HTTP solve?

Suppose a client wants product `101` from a server.

TCP can reliably carry bytes between them, but TCP does not know whether those bytes mean:

- Retrieve a product
- Create an order
- Report an error
- Return JSON
- Return an image

HTTP provides the shared message format and meaning.

It allows the client to express:

> “Please retrieve product 101. I can accept JSON.”

It allows the server to respond:

> “The request succeeded. Here is the product in JSON format.”

HTTP is therefore an **application-layer request–response protocol**:

1. A client sends an HTTP request.
2. A server interprets it and performs some work.
3. The server sends an HTTP response.

The client could be a browser, Postman, a mobile app, or another backend service. The server could be Uvicorn/FastAPI, another web server, an API gateway, or a load balancer acting on behalf of an application.

---

### The components of an HTTP request

The examples below use HTTP/1.1 notation because it is easy to read. HTTP/2 and HTTP/3 carry equivalent request information using different framing and transport details.

Here is a complete simplified request:

```http
GET /products/101 HTTP/1.1
Host: api.example.com
Accept: application/json
X-Correlation-ID: req-123
```

An HTTP request has these parts:

#### 1. Request line

```http
GET /products/101 HTTP/1.1
```

| Part | Meaning |
|---|---|
| `GET` | Method: the action the client wants to perform |
| `/products/101` | Request target: the resource path being requested |
| `HTTP/1.1` | HTTP version used to represent this message |

The URL may also contain a query string:

```http
GET /products?category=electronics&limit=10 HTTP/1.1
```

Here, `/products` is the path and the values after `?` are query parameters.

#### 2. Request headers

```http
Host: api.example.com
Accept: application/json
X-Correlation-ID: req-123
```

Headers carry metadata about the request.

In this example:

- `Host` identifies the target hostname.
- `Accept` says the client can process a JSON response.
- `X-Correlation-ID` helps trace the request across services.

#### 3. Blank line

A blank line separates the headers from the optional body.

#### 4. Request body

A body carries data when the request needs one. For example:

```http
POST /products HTTP/1.1
Host: api.example.com
Content-Type: application/json
Accept: application/json

{
  "name": "Keyboard",
  "price": 2500
}
```

Here:

- The method is `POST`.
- The target is `/products`.
- `Content-Type` says the request body contains JSON.
- The JSON document is the request body.

Not every request has a body. A typical `GET` request usually sends its inputs through the path, query parameters, and headers.

---

### The components of an HTTP response

The server might answer the earlier `GET /products/101` request with:

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 28
X-Correlation-ID: req-123

{"id":101,"name":"Keyboard"}
```

An HTTP response has these parts:

#### 1. Status line

```http
HTTP/1.1 200 OK
```

| Part | Meaning |
|---|---|
| `HTTP/1.1` | HTTP version used for the response |
| `200` | Machine-readable status code |
| `OK` | Human-readable reason phrase |

The status code tells the client the outcome at the HTTP level. Examples include:

- `200 OK` — the request succeeded.
- `201 Created` — a resource was created.
- `404 Not Found` — the requested resource was not found.
- `422 Unprocessable Content` — the input could not be processed.
- `500 Internal Server Error` — the server encountered an unexpected failure.

#### 2. Response headers

```http
Content-Type: application/json
Content-Length: 28
X-Correlation-ID: req-123
```

These describe the response:

- `Content-Type` says the response body is JSON.
- `Content-Length` gives the body size in bytes in this example.
- `X-Correlation-ID` returns the request-tracing identifier.

#### 3. Blank line

A blank line separates the response headers from the response body.

#### 4. Response body

```json
{"id":101,"name":"Keyboard"}
```

The body contains the returned representation of the product.

A response does not always contain a body. For example, a successful `204 No Content` response must not include response content.

---

### One complete HTTP conversation

```text
Client
  │
  │  GET /products/101
  │  Accept: application/json
  ▼
Server
  │
  │  200 OK
  │  Content-Type: application/json
  │  {"id": 101, "name": "Keyboard"}
  ▼
Client
```

HTTP defines what these messages mean. TCP carries the bytes reliably for HTTP/1.1 and HTTP/2, while IP helps route them to the correct machine.

### HTTP does not do every networking job

HTTP does not itself:

- Convert a hostname into an IP address—that is DNS.
- Choose the application on a machine—that involves a port and socket.
- Guarantee ordered byte delivery—that is TCP for HTTP/1.1 and HTTP/2.
- Encrypt the conversation—that is TLS when HTTPS is used.

This separation explains why an HTTP request can be perfectly valid but still fail before reaching FastAPI because DNS resolution, connection establishment, or TLS setup failed.

### Is HTTP stateless?

HTTP is described as **stateless** because each request is an independent message. HTTP does not require the server to remember earlier requests to understand the current one.

Applications can still create stateful user experiences by building mechanisms on top of HTTP, such as:

- Cookies
- Session identifiers
- Access tokens
- Database records

For example, the browser may send a session cookie with every request. The application uses that value to find stored session state, but the HTTP request itself remains a separate request.

---


## ➡️ Next Part

Continue with [Part 2 — HTTPS and Production Request Paths](02_HTTPS_And_Production_Request_Paths.md) to learn how TLS, proxies, HTTP versions, and production timeouts affect the request journey.
