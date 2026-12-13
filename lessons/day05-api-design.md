# Day 5: API Design

**Week 1: Building blocks · ~75 min**

## Why it matters
In most interviews you'll define the API (Application Programming Interface) right after the requirements. A clean API shows you understand the product before you draw boxes. Idempotency also comes up constantly in fintech interviews like Plaid.

## Learn

### 1. REST vs gRPC vs GraphQL
| | REST (Representational State Transfer) | gRPC (Google Remote Procedure Call) | GraphQL |
|---|---|---|---|
| Format | JSON (JavaScript Object Notation) over HTTP (Hypertext Transfer Protocol) | Protobuf (binary) over HTTP/2 | JSON over HTTP |
| Strengths | Simple, universal, cacheable | Fast, strongly typed, streaming | Client picks exactly the fields it needs |
| Weaknesses | Can fetch too much or too little | Harder in browsers, less readable | Complex caching, expensive queries possible |
| Best for | Public APIs, CRUD (Create, Read, Update, Delete) | Service-to-service calls | Complex frontends with varied data needs |

**Default in interviews:** REST for client-facing APIs; mention gRPC for internal service-to-service calls.

### 2. REST design rules
- **Resources are nouns, HTTP methods are verbs:**
  ```
  GET    /users/123            read
  POST   /users                create
  PATCH  /users/123            partial update
  DELETE /users/123            delete
  GET    /users/123/orders     nested resource
  ```
- **Use proper status codes:** 201 on create, 404 not found, 409 conflict, 429 rate-limited.
- **Version the API:** `/v1/users`, or a header. Never break existing clients.

### 3. Pagination
- **Offset:** `?offset=40&limit=20`.
  - **Pros:** simple.
  - **Cons:** slow on deep pages (the database still scans the skipped rows); items shift if data changes between requests.
- **Cursor (keyset):** `?cursor=<last_id>&limit=20`, which runs a query like `WHERE id > last_id ORDER BY id LIMIT 20`.
  - **Pros:** fast at any depth and stable when data changes.
  - Use cursors for feeds and large lists.

### 4. Idempotency
- **What it means:** repeating a request has the same effect as sending it once.
- **Why it matters:** networks fail. A client that times out doesn't know whether the server processed the request, so it retries. Without idempotency, you might charge a customer twice.
- **Idempotency keys:**
  ```
  POST /payments
  Idempotency-Key: 7f3c-...   (client-generated UUID)
  ```
  1. On the first request, the server stores `key → result` and processes the payment.
  2. On a retry with the same key, it returns the stored result without processing again.
  3. Keys expire after a while (Stripe keeps them 24 hours).
  4. The key check and the write must be atomic. Use a unique constraint on the key in the database.
- **This is critical for payments** and comes up again on Day 27.

### 5. Other API concerns
- **Authentication:**
  - API keys for server-to-server calls.
  - OAuth (Open Authorization) 2.0 / JWT (JSON Web Token) for users.
- **Rate limiting:** per user or API key; return 429 with a `Retry-After` header (Day 17).
- **Validation:** reject bad input at the edge with a clear 400 error. *Pydantic is exactly this pattern in Python.*
- **Errors:** use a consistent shape, for example:
  ```json
  {"error": {"code": "card_declined", "message": "..."}}
  ```
- **Async operations:** for slow work, return `202 Accepted` with a job ID (identifier); the client polls `GET /jobs/{id}` or receives a webhook.

## Interview angle
- **List 3–5 core endpoints** with their key parameters and response shape. Don't design every endpoint.
- **Mention pagination** on any list endpoint and **idempotency** on any create or payment endpoint.

## Exercise
1. Design the API for a simple Venmo-style app: users, payments between users, and payment history. Include pagination and idempotency.
2. Rewrite this endpoint in a RESTful style: `POST /getUserOrders?userId=5`.
3. Sketch how a server stores and checks idempotency keys (table schema plus pseudocode). Handle two retries that arrive at the same moment.

## Check yourself
<details><summary>Why is cursor pagination better for an infinite-scroll feed?</summary>
Offset pagination gets slower on deep pages and shows duplicates or skips items when new posts arrive. A cursor anchors to the last item seen, so results stay stable and fast.
</details>

<details><summary>Is PUT idempotent? Is POST?</summary>
PUT is: replacing a resource with the same data twice gives the same result. POST is not: two POSTs usually create two resources, which is why payment APIs add idempotency keys.
</details>

<details><summary>How do you make the idempotency check safe under concurrent retries?</summary>
Insert the key with a unique constraint before processing (or in the same transaction). The second insert fails, and that request waits for or returns the first request's stored result.
</details>

## Read more
- Stripe API docs: "Idempotent requests" (short, and the industry standard)
- Microsoft REST API Guidelines (GitHub)
