# Topic 07A — Resource APIs and Service Contracts

> **Single learning goal:** Choose a communication approach by first identifying who initiates communication, who must send data, and how long the interaction lasts.

## 🪜 How to Study This Topic

Do **not** try to learn all six mechanisms from this comparison document in one pass. REST is our known baseline; the others will be learned through small implementations, one at a time.

Use this sequence:

1. **REST baseline** — recall the request-response model you already know.
2. **Webhook** — ordinary HTTP, but one server becomes the client of another server.
3. **Server-Sent Events (SSE)** — keep one HTTP response open so the server can send a stream of updates.
4. **WebSocket** — keep a connection open so either side can send messages.
5. **GraphQL** — change how the client asks for and shapes data.
6. **gRPC** — call strongly defined service methods using a generated contract.

For each mechanism:

1. Read only its short section in this document.
2. Run its focused micro-lab.
3. Draw or explain who initiates communication, which direction data travels, and when the connection closes.
4. Compare it with the REST request-response flow.
5. Answer interview questions only after the implementation makes sense.

The rest of this file is a **reference**, not a lecture that must be memorized before touching code.

---

## 🌱 One Product System, Different Communication Problems

Our Product API currently uses operations such as:

```http
GET /products/101
POST /products
DELETE /products/101
```

This works well when a client requests or changes a resource and receives a response.

Now the system grows:

1. A mobile client wants normal product operations.
2. A dashboard wants products, stores, and suppliers in one custom-shaped response.
3. An internal inventory service needs a strongly defined service contract.
4. A warehouse screen must both send and receive live messages.
5. A browser needs only a continuous stream of stock updates.
6. An external supplier must be notified when a product is created.

These are different interaction problems. Choosing one technology for all six would create unnecessary difficulty.

---

## 🧭 Start With the Direction of Communication

Before choosing a technology, ask:

1. **Who starts the interaction?**
2. **Does data need to travel in one direction or both directions?**
3. **Does the connection end after one response or remain open?**
4. **Is the other side a browser, mobile app, internal service, or external company?**
5. **Does the caller need resource operations, flexible data selection, remote methods, or event notifications?**

A first mental model is:

| Need | Natural starting point |
|---|---|
| Client requests or changes resources | REST-style HTTP API |
| Client chooses a custom data shape | GraphQL |
| Internal service calls a strongly typed remote method | gRPC |
| Client and server exchange live messages | WebSocket |
| Server continuously pushes updates to a client | Server-Sent Events |
| One server notifies another server after an event | Webhook |

This table is a starting point, not an automatic decision. Operational constraints and existing infrastructure still matter.

---

## 🧩 These Terms Are Not the Same Kind of Thing

| Name | What it is |
|---|---|
| REST | An architectural style with constraints for distributed systems |
| GraphQL | A query language and execution model built around a typed schema |
| gRPC | A Remote Procedure Call framework, commonly using Protocol Buffers and HTTP/2 |
| WebSocket | A protocol for persistent, two-way communication |
| Server-Sent Events | An HTTP mechanism for a server to stream text events to a client |
| Webhook | An application pattern in which one server calls another server’s HTTP endpoint after an event |

For practical backend work, people often compare them because each can connect applications. A Technical Lead should also recognize that they solve different categories of problems.

---

## 1. REST-Style HTTP — Work With Resources

### The problem

A mobile application needs to:

- Read product `101`
- List products
- Create a product
- Change a product
- Delete a product

A resource-oriented HTTP interface is a natural fit:

```http
GET    /products/101
GET    /products?category=electronics
POST   /products
PATCH  /products/101
DELETE /products/101
```

Here:

- The URI identifies the resource or collection.
- The HTTP method expresses the operation’s semantics.
- Headers provide metadata.
- The body carries a representation.
- The status code communicates the result.

### What does REST mean?

REST stands for **Representational State Transfer**. It is an architectural style, not a wire protocol and not simply “JSON over HTTP.”

One central idea is that clients interact with **resources through representations**. Product `101` is the resource; the JSON document returned by the server is one representation of its state.

Full REST includes architectural constraints such as a uniform interface, stateless interactions, cacheability, client-server separation, layered systems, and optional code-on-demand. Many production APIs called “REST APIs” are more accurately described as **REST-style or resource-oriented HTTP APIs** because they apply only part of the full style.

For this roadmap, our immediate design skill is resource-oriented HTTP: meaningful resource paths, standard HTTP methods, accurate status codes, and predictable representations.

### Strengths

- Familiar to browsers, mobile clients, API tools, gateways, and developers
- Uses standard HTTP semantics and caching mechanisms
- Easy to inspect with tools such as curl and Postman
- Works well for public APIs and conventional resource operations
- Each request can be handled independently

### Costs and design risks

- A client may need several requests to assemble a complex screen.
- Fixed responses may return fields a particular client does not need.
- Poor endpoint design can create action-heavy paths such as `/doSomething` everywhere.
- API evolution and compatibility still require discipline.

Several requests or a large response do not automatically justify replacing REST. Pagination, filters, field selection, aggregation endpoints, and caching may solve the actual issue more simply.

---

## 2. GraphQL — Let the Client Select the Data Shape

### The problem

A product-details screen needs:

- Product name and price
- Store name
- Supplier name
- Only the last two reviews

A resource API might require multiple calls or an endpoint designed specifically for that screen.

With GraphQL, the client describes the fields it needs:

```graphql
query {
  product(id: 101) {
    name
    price
    store {
      name
    }
    supplier {
      name
    }
    reviews(limit: 2) {
      rating
      comment
    }
  }
}
```

A GraphQL response follows the requested shape:

```json
{
  "data": {
    "product": {
      "name": "Keyboard",
      "price": 2500,
      "store": {"name": "Central Store"},
      "supplier": {"name": "Input Devices Ltd"},
      "reviews": [
        {"rating": 5, "comment": "Excellent"},
        {"rating": 4, "comment": "Good"}
      ]
    }
  }
}
```

### What GraphQL changes

Instead of designing a separate URL for every data shape, the server exposes a **typed schema**. Clients send operations against that schema.

The principal operation types are:

- **Query** — read data
- **Mutation** — request a change
- **Subscription** — receive ongoing results, using a supported transport

GraphQL is not a database. The server decides how each field is resolved. Data may come from databases, REST APIs, gRPC services, caches, or other sources.

GraphQL is commonly served through an HTTP endpoint such as `POST /graphql`, but GraphQL and HTTP are separate layers.

### How can GraphQL be served through HTTP?

GraphQL does not replace HTTP in this setup. A GraphQL operation is placed **inside** a valid HTTP request.

A useful analogy is:

```text
HTTP    = envelope and delivery rules
GraphQL = instructions written inside the envelope
JSON    = representation carrying those instructions
```

When GraphiQL executes:

```graphql
query {
  product(id: 101) {
    name
    price
  }
}
```

the browser sends an HTTP request conceptually like:

```http
POST /graphql HTTP/1.1
Host: 127.0.0.1:8000
Content-Type: application/json
Accept: application/json

{
  "query": "query { product(id: 101) { name price } }"
}
```

All normal HTTP components are present:

| HTTP component | Value |
|---|---|
| Method | `POST` |
| Path | `/graphql` |
| Headers | `Content-Type`, `Accept`, authorization and other metadata |
| Body | JSON containing the GraphQL operation |

The server returns a normal HTTP response:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "data": {
    "product": {
      "name": "Keyboard",
      "price": 2500
    }
  }
}
```

HTTP provides the method, URL, headers, request-body transport, status code, and response delivery. GraphQL defines the schema, operation types, field selection, validation, and execution rules inside that exchange.

A GraphQL request can receive `200 OK` while the response contains an `errors` field. HTTP status communicates transport-level success, while GraphQL errors communicate operation or field-level failure. The API should document how clients interpret this combination.

#### HTTP method versus GraphQL operation type

These terms belong to different layers:

| HTTP layer | GraphQL layer |
|---|---|
| `POST /graphql` | `query` |
| `POST /graphql` | `mutation` |

For example, a GraphQL mutation can still be transported inside an HTTP `POST`:

```http
POST /graphql HTTP/1.1
Content-Type: application/json

{
  "query": "mutation CreateProduct($name: String!, $price: Int!) { createProduct(name: $name, price: $price) { id name } }",
  "variables": {
    "name": "Mouse",
    "price": 1200
  }
}
```

Here:

- `POST` tells the HTTP server how the request is transported.
- `mutation` tells the GraphQL engine that the operation may change server-side data.

#### What happens inside our FastAPI service?

```text
1. Uvicorn receives an HTTP request
              ↓
2. FastAPI matches /graphql
              ↓
3. GraphQLRouter reads the HTTP body
              ↓
4. Strawberry parses the GraphQL operation
              ↓
5. GraphQL validates it against the schema
              ↓
6. Resolvers obtain or modify the data
              ↓
7. The GraphQL result is placed in an HTTP response
```

FastAPI and Uvicorn still handle HTTP. Strawberry understands and executes the GraphQL document carried inside the request.

Using HTTP lets GraphQL reuse existing infrastructure such as:

- DNS, IP, TCP, and TLS
- Authentication and tracing headers
- Load balancers and API gateways
- Proxies, logs, monitoring, and browser clients

GraphQL can be mapped to other transports for particular needs, but queries and mutations are commonly served over HTTP.

#### How to verify it in the lab

In the browser developer tools:

1. Open the **Network** tab.
2. Execute a query in GraphiQL.
3. Select the `/graphql` request.
4. Inspect **Headers** and **Payload**.

You should find an HTTP method, URL, and headers, followed by a JSON payload containing fields such as:

```json
{
  "query": "...",
  "variables": {},
  "operationName": null
}
```

The precise mental model is:

> GraphQL defines what data operations mean and which fields the client selects. HTTP transports that GraphQL operation and its result between the client and server.

### Strengths

- Clients can request a precise, nested data shape.
- The schema provides a discoverable, typed contract.
- It can reduce client-side coordination across related data.
- It can support several client types whose field needs differ.

### Costs and design risks

- A simple-looking query can trigger many backend calls or N+1 database queries.
- Authorization must be enforced at the appropriate object and field boundaries.
- Query depth, breadth, aliases, and complexity may need limits.
- HTTP caching and observability can be less direct than with distinct resource URLs.
- The schema can become difficult to govern if ownership is unclear.

Choose GraphQL because clients genuinely need flexible, connected data. Do not choose it only to avoid designing HTTP endpoints.

---

## 3. gRPC — Ask Another Application to Run a Method

### Begin with the problem, not the technology

Imagine that we have two separate applications:

- **Order Service** — creates customer orders
- **Inventory Service** — owns the current stock quantity

When an order contains two keyboards, the Order Service must ask the Inventory Service:

> Can you reserve two units of product 101?

Because these are separate applications, the Order Service cannot directly run a Python function inside the Inventory Service's process. It must send a message across the network and wait for a response.

We already know one way to design this with a REST-style API:

~~~http
POST /products/101/reservations HTTP/1.1
Content-Type: application/json

{
  "quantity": 2
}
~~~

The Inventory Service might respond with JSON:

~~~json
{
  "reserved": true,
  "remaining_quantity": 8
}
~~~

This is a perfectly valid design. gRPC gives us a different model for the same service-to-service communication problem.

### First principle: what does RPC mean?

**RPC** stands for **Remote Procedure Call**.

Break the name into three parts:

| Word | Meaning |
|---|---|
| Remote | The code runs in another process, usually on another machine or container |
| Procedure | A named operation or method, such as <code>ReserveStock</code> |
| Call | The client asks the remote application to run that operation |

With gRPC, the Order Service thinks in terms of calling a service method:

~~~text
InventoryService.ReserveStock(
    product_id=101,
    quantity=2
)
~~~

The method may look similar to an ordinary Python method call, but it is not local:

~~~python
response = stub.ReserveStock(request, timeout=3)
~~~

The real method runs inside the Inventory Service. The generated <code>stub</code> performs the network work needed to reach it.

A useful first mental model is:

~~~text
Normal Python call:
My code → function in the same Python process

gRPC call:
My code → generated client code → network → another application → remote method
~~~

### Why not simply send JSON ourselves?

We can. That is what we commonly do with REST-style HTTP APIs.

However, when many internal services communicate, every team must agree on details such as:

- The service method or endpoint
- The request fields and their data types
- The response fields and their data types
- Which fields are required
- How client code serializes and sends the request
- How server code receives and validates it
- How errors are represented

If these details exist only in documentation, the documentation and implementation can drift apart.

gRPC starts with a machine-readable **contract**. Tools use that contract to generate part of the client and server code.

### The contract: <code>inventory.proto</code>

In our lab, the contract is written in a Protocol Buffers file:

~~~proto
syntax = "proto3";

package inventory;

service InventoryService {
  rpc ReserveStock(ReserveStockRequest) returns (ReserveStockResponse);
}

message ReserveStockRequest {
  int64 product_id = 1;
  int32 quantity = 2;
}

message ReserveStockResponse {
  bool reserved = 1;
  int32 remaining_quantity = 2;
  string message = 3;
}
~~~

Read it as plain English:

> There is a service named InventoryService. It provides a remote method named ReserveStock. The method accepts one ReserveStockRequest and returns one ReserveStockResponse.

The request contains:

| Field | Type | Meaning |
|---|---|---|
| <code>product_id</code> | 64-bit integer | Product whose stock should be reserved |
| <code>quantity</code> | 32-bit integer | Number of units requested |

The response contains:

| Field | Type | Meaning |
|---|---|---|
| <code>reserved</code> | Boolean | Whether the reservation succeeded |
| <code>remaining_quantity</code> | 32-bit integer | Stock left after the attempt |
| <code>message</code> | String | Explanation of the outcome |

This contract is not Python-specific. A Python Order Service could call an Inventory Service written in Java, Go, or another supported language, as long as both sides use compatible code generated from the same contract.

### What do <code>= 1</code>, <code>= 2</code>, and <code>= 3</code> mean?

Consider:

~~~proto
message ReserveStockRequest {
  int64 product_id = 1;
  int32 quantity = 2;
}
~~~

The numbers are **field identifiers in the Protocol Buffer binary message**.

They are not:

- Default values
- Array positions
- Validation limits
- The values that will be sent

For example, this Python request:

~~~python
ReserveStockRequest(product_id=101, quantity=2)
~~~

contains the values <code>101</code> and <code>2</code>. The field numbers tell the receiver which encoded value belongs to <code>product_id</code> and which belongs to <code>quantity</code>.

Once a field number is used in a published contract, it should not later be reused for a different meaning. Contract compatibility will be explored in a later topic.

### What is Protocol Buffers?

Protocol Buffers, often shortened to **Protobuf**, provides:

1. A language for defining structured messages and services in a <code>.proto</code> file
2. Tools that generate code for supported programming languages
3. A compact binary format for encoding the messages sent across the network

In our earlier REST labs, we could read the JSON body directly:

~~~json
{
  "product_id": 101,
  "quantity": 2
}
~~~

A normal gRPC call commonly sends the corresponding Protobuf message in binary form. The values are still present, but the network payload is designed for programs rather than for people reading it manually.

This is why ordinary curl or a browser Network panel is less convenient for inspecting native gRPC calls. Tools such as grpcurl, Postman with gRPC support, or gRPC-aware observability tools are more appropriate.

### Why do we generate Python files?

Our applications cannot directly import a <code>.proto</code> file as normal Python classes. We run the Protocol Buffer compiler with the gRPC plugin:

~~~cmd
uv run python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. inventory.proto
~~~

It generates two files for this lab:

| Generated file | What it gives us |
|---|---|
| <code>inventory_pb2.py</code> | Python message classes such as <code>ReserveStockRequest</code> and <code>ReserveStockResponse</code> |
| <code>inventory_pb2_grpc.py</code> | Client stub, server base class, and server registration function |

Think of generation as building a typed adapter from the shared contract:

~~~text
inventory.proto
      ↓ code generation
Python message classes + client stub + server interface
~~~

Generated files should not be edited manually. If the contract changes, regenerate them. Manual edits would be overwritten and could make the generated code disagree with the contract.

### What is a client stub?

A **stub** is a generated client-side object that represents the remote service.

Our client creates it like this:

~~~python
channel = grpc.insecure_channel("127.0.0.1:50051")
stub = inventory_pb2_grpc.InventoryServiceStub(channel)
~~~

Then the client creates a typed request:

~~~python
request = inventory_pb2.ReserveStockRequest(
    product_id=101,
    quantity=2,
)
~~~

Finally, it calls:

~~~python
response = stub.ReserveStock(request, timeout=3)
~~~

The stub hides repetitive networking work. Conceptually, it:

1. Checks that it received the expected generated message type.
2. Converts the request object into Protobuf bytes.
3. Builds the gRPC request.
4. Sends it through the channel to the remote server.
5. Waits for a response or deadline.
6. Converts the response bytes into <code>ReserveStockResponse</code>.
7. Returns that response object to our Python code.

The stub does not make the call local. It only makes a remote call easier to write.

### What is a gRPC channel?

The channel represents the client's communication route to a gRPC server:

~~~python
grpc.insecure_channel("127.0.0.1:50051")
~~~

Here:

- <code>127.0.0.1</code> identifies the machine.
- <code>50051</code> identifies the listening gRPC server application.
- <code>insecure</code> means this local lab does not use TLS.

In production, an appropriately secured channel would normally use TLS and service authentication rather than `insecure_channel`.

The channel is a higher-level gRPC abstraction, not merely a raw socket. The gRPC library manages connection-related work beneath it and can reuse an underlying HTTP/2 connection for multiple calls.

In production, an appropriately secured channel would normally be used rather than <code>insecure_channel</code>.

### What happens on the server?

The generated server code defines the interface that our implementation must follow:

~~~python
class InventoryService(
    inventory_pb2_grpc.InventoryServiceServicer
):
    def ReserveStock(self, request, context):
        ...
~~~

Our code supplies the business logic:

1. Validate the quantity.
2. Check whether the product exists.
3. Check available stock.
4. Reserve the stock if possible.
5. Return a generated <code>ReserveStockResponse</code>.

The implementation is registered with the gRPC server:

~~~python
inventory_pb2_grpc.add_InventoryServiceServicer_to_server(
    InventoryService(),
    server,
)
~~~

This registration tells the gRPC server:

> When a client calls InventoryService.ReserveStock, dispatch the request to the ReserveStock method in this implementation.

### The complete journey of our lab call

Suppose the client runs:

~~~cmd
uv run python client.py 101 2
~~~

The complete journey is:

1. <code>client.py</code> creates <code>ReserveStockRequest(product_id=101, quantity=2)</code>.
2. The generated <code>InventoryServiceStub</code> serializes it into Protobuf binary bytes.
3. gRPC frames the call and sends it through an HTTP/2 connection to <code>127.0.0.1:50051</code>.
4. The operating system delivers the bytes to the server listening on port <code>50051</code>.
5. The gRPC server identifies the service and method.
6. Generated server code deserializes the bytes into a Python request object.
7. It calls our <code>InventoryService.ReserveStock</code> implementation.
8. Our business logic updates the in-memory stock and creates a response object.
9. Generated code serializes the response into Protobuf bytes.
10. gRPC sends the response through the network connection.
11. The client stub deserializes it into a Python response object.
12. <code>client.py</code> reads <code>response.reserved</code>, <code>response.remaining_quantity</code>, and <code>response.message</code>.

The layers are:

~~~text
Python request object
        ↓
Generated gRPC client stub
        ↓
Protocol Buffer binary message
        ↓
gRPC messages carried by HTTP/2
        ↓
TCP connection
        ↓
IP network
        ↓
gRPC server and generated dispatcher
        ↓
Our ReserveStock business method
~~~

TLS would protect the network transport in a secured production setup. The local lab deliberately leaves it out so we can focus on the RPC flow first.

### Is gRPC replacing HTTP?

Not exactly.

Native gRPC commonly uses **HTTP/2 as its transport**. HTTP/2 carries the gRPC messages between client and server.

However, application developers usually do not manually design HTTP paths, JSON bodies, or HTTP status handling for each gRPC method. The gRPC framework and generated code handle those transport details according to the gRPC protocol.

Compare the two mental models:

~~~text
REST-style code:
POST /products/101/reservations
JSON request
HTTP status + JSON response

gRPC code:
InventoryService.ReserveStock(request)
Protobuf request
gRPC status + Protobuf response
~~~

HTTP/2 is still underneath gRPC, just as TCP is underneath HTTP/2. The abstraction presented to our application is a remote service method rather than a resource-oriented HTTP endpoint.

### Why HTTP/2?

HTTP/2 provides capabilities useful to gRPC, including:

- Multiple concurrent streams over one connection
- Efficient binary framing
- Header compression
- Long-lived streaming

You do not need to understand HTTP/2 frames to complete this first gRPC lab. For now, remember:

> Protobuf defines the structured messages, generated code helps both applications use the contract, and gRPC transports those messages using HTTP/2.

### One request and one response: unary RPC

Our <code>ReserveStock</code> method is a **unary RPC**:

~~~text
Client ── one request ──► Server
Client ◄── one response ── Server
~~~

gRPC also supports streaming forms:

| Form | Request and response shape | Example |
|---|---|---|
| Unary | One request, one response | Reserve stock |
| Server streaming | One request, many responses | Stream a large report |
| Client streaming | Many requests, one response | Upload readings in batches |
| Bidirectional streaming | Both sides send a stream | Live coordination between services |

We will not implement streaming yet. The first goal is to understand one remote method call clearly.

### Three different outcomes in the lab

A Technical Lead must distinguish a normal business outcome from an RPC failure.

#### 1. Successful reservation

~~~text
reserved: True
remaining_quantity: 8
message: Stock reserved
~~~

The remote call worked and the business action succeeded.

#### 2. Valid call but insufficient stock

~~~text
reserved: False
remaining_quantity: 10
message: Insufficient stock
~~~

The remote call also worked. The server understood and processed it, but the business answer was “no.”

This is similar to a function returning a valid result that represents rejection.

#### 3. gRPC status error

Examples from the lab include:

- <code>INVALID_ARGUMENT</code> — quantity is zero or negative
- <code>NOT_FOUND</code> — the product does not exist
- <code>UNAVAILABLE</code> — the client cannot reach the running service

In these cases, the client receives a gRPC error status rather than a normal <code>ReserveStockResponse</code>.

gRPC has its own status model. The application sees statuses such as <code>NOT_FOUND</code> instead of directly receiving an HTTP <code>404</code> as it would from a REST-style endpoint.

### Why does the client use a timeout?

Our client calls:

~~~python
response = stub.ReserveStock(request, timeout=3)
~~~

A remote service could be slow, unreachable, overloaded, or waiting on another dependency. Without a deadline, the caller might wait much longer than its own request can tolerate.

The three-second timeout means:

> If the operation cannot complete within this caller's allowed time, stop waiting and report a deadline-related failure.

The correct duration depends on the complete request path and business requirement. Three seconds is only a lab value.

### Why a gRPC method must not be treated like a local method

This call:

~~~python
response = stub.ReserveStock(request, timeout=3)
~~~

looks deceptively simple. Unlike an ordinary local function, it can fail because of:

- DNS failure
- No server listening
- Network interruption
- TLS or authentication failure
- Load balancer failure
- Server overload
- Deadline expiry
- Server restart
- Invalid or incompatible contract
- Remote application error

It also has network latency, even when it succeeds.

Retries require care. If the caller times out after the server has already reserved stock, retrying blindly could reserve the stock twice. The operation's idempotency and request identity must be considered before enabling retries.

### REST-style HTTP versus gRPC

| Question | REST-style HTTP | gRPC |
|---|---|---|
| Main API model | Resources | Services and remote methods |
| Example | <code>POST /products/101/reservations</code> | <code>InventoryService.ReserveStock(...)</code> |
| Common contract | OpenAPI plus request/response schemas | <code>.proto</code> service and message definitions |
| Common payload | Human-readable JSON | Compact Protobuf binary |
| Client code | HTTP client or generated SDK | Generated stub |
| Application result errors | HTTP status codes plus response body | gRPC status codes plus details |
| Browser friendliness | Native and straightforward | Usually needs gRPC-Web or a gateway |
| Common fit | Public APIs and resource operations | Controlled internal service-to-service communication |

REST is not inferior to gRPC, and gRPC is not automatically the correct internal choice. They offer different programming and operational models.

### When gRPC is a reasonable choice

Consider gRPC when:

- Services communicate frequently inside a controlled environment.
- Teams want one strongly typed contract shared across languages.
- Generated clients reduce repetitive integration code.
- Efficient binary messages matter.
- Streaming is a real requirement.
- The platform, gateways, observability tools, and developers can support it.

REST-style HTTP may remain simpler when:

- The API is public or used directly by browsers.
- Easy inspection with curl and ordinary HTTP tools matters.
- Resource semantics and HTTP caching are useful.
- Consumers cannot easily use generated gRPC clients.
- The team does not need gRPC's contract or streaming model.

A system can use both—for example, REST for public clients and gRPC between internal services.

### First-pass summary

Do not try to memorize every implementation detail yet. Keep this sequence in mind:

1. Two separate applications need to communicate.
2. gRPC models the interaction as a call to a named remote service method.
3. A <code>.proto</code> file defines the method and message types.
4. Tools generate Python messages, a client stub, and server interfaces.
5. The client calls the stub with a generated request object.
6. The stub serializes it into Protobuf binary data.
7. gRPC carries it over HTTP/2 to the remote server.
8. The server dispatches it to our business method.
9. The response makes the reverse journey.
10. Although it looks like a local call, it is a network operation with latency and failure modes.

Now use the [gRPC micro-lab](Hands_On/05_gRPC/README.md) to observe each step rather than trying to remember it only from the notes.

---


## ➡️ Next Part

Continue with [Part 2 — Persistent and Event-Driven Communication](02_Persistent_And_Event_Driven_Communication.md) to learn about WebSocket, SSE, and webhooks.
