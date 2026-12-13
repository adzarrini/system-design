# Day 1: How the Web Works

**Week 1: Building blocks · ~75 min**

## Why it matters
Every system design starts with a client sending a request over a network. If you can explain what happens between "user clicks" and "server responds", you can reason about where latency comes from and where things fail.

## Learn

### 1. What happens when you type a URL
1. **DNS (Domain Name System) lookup:** the browser turns `example.com` into an IP (Internet Protocol) address. It checks the browser cache, then the OS (Operating System) cache, then asks a recursive resolver (often your ISP [Internet Service Provider] or 8.8.8.8). The resolver walks the hierarchy: root servers, then `.com` servers, then the domain's authoritative server.
2. **TCP (Transmission Control Protocol) connection:** a three-way handshake: SYN → SYN-ACK → ACK (synchronize → synchronize-acknowledge → acknowledge) sets up a reliable connection. That's one round trip before any data moves.
3. **TLS (Transport Layer Security) handshake (HTTPS: Hypertext Transfer Protocol Secure):** client and server agree on encryption keys and the server proves its identity with a certificate. TLS 1.3 takes one more round trip.
4. **HTTP (Hypertext Transfer Protocol) request:** for example `GET /index.html`, with headers (cookies, auth, content type).
5. **Server processing:** a load balancer routes the request to an app server, which may call caches, databases and other services.
6. **HTTP response:** status code, headers and body. The browser then fetches CSS (Cascading Style Sheets), JS (JavaScript) and images, often from a CDN (Content Delivery Network).

### 2. DNS in more depth
- **Record types:**
  - `A` (Address record): name → IPv4 (Internet Protocol version 4) address
  - `AAAA` (IPv6 [Internet Protocol version 6] address record, "quad-A"): name → IPv6 address
  - `CNAME` (Canonical Name): alias to another name
  - `MX` (Mail Exchange): mail server
  - `NS` (Name Server): which servers are authoritative for the domain
- **TTL (Time To Live)** controls how long resolvers cache an answer. Low TTL means faster failover but more DNS traffic.
- **DNS for load balancing:**
  - **Round-robin DNS** returns several IPs.
  - **GeoDNS** returns the closest data center.
  - Both are coarse, because clients cache answers.

### 3. TCP vs UDP
| | TCP | UDP (User Datagram Protocol) |
|---|---|---|
| Connection | Yes (handshake) | No |
| Reliability | Retransmits lost packets, keeps order | Fire and forget |
| Speed | Slower to start, flow and congestion control | Lower latency |
| Used for | HTTP/1.1, HTTP/2, databases, most APIs (Application Programming Interfaces) | Video calls, gaming, DNS queries, QUIC (Quick UDP Internet Connections, HTTP/3) |

### 4. HTTP essentials
- **Methods:**
  - `GET` (read)
  - `POST` (create)
  - `PUT` (replace)
  - `PATCH` (partial update)
  - `DELETE`
- **Idempotent methods** give the same result if repeated: `GET`, `PUT`, `DELETE`. `POST` is not idempotent.
- **Status codes:**
  - `2xx` success: 200 OK, 201 Created, 204 No Content
  - `3xx` redirect: 301 permanent, 302 temporary, 304 not modified
  - `4xx` client error: 400, 401 unauthenticated, 403 forbidden, 404, 409 conflict, 429 too many requests
  - `5xx` server error: 500, 502 bad gateway, 503 unavailable, 504 gateway timeout
- **Versions:**
  - **HTTP/1.1:** one request at a time per connection (keep-alive reuses connections).
  - **HTTP/2:** multiplexes many requests over one TCP connection and compresses headers.
  - **HTTP/3:** runs over QUIC (UDP), so one lost packet doesn't block the other streams.

### 5. Stateless vs stateful communication
- HTTP is **stateless**: each request carries everything the server needs (cookies, tokens).
- **Long-lived connections** for real-time updates:
  - **WebSockets:** full duplex over one TCP connection.
  - **Server-Sent Events:** server → client stream.
  - **Long polling:** the client holds a request open until data arrives.
- You'll use these on Day 25 (chat system).

## Interview angle
- "Walk me through what happens when you type a URL (Uniform Resource Locator)" is a classic warm-up. Give the six steps above in about 60 seconds.
- In designs, each network hop adds latency. Interviewers like it when you notice round trips (TCP + TLS handshakes are why connection reuse and CDNs matter).

## Exercise
1. Run `dig example.com` and `dig +trace example.com` in your terminal. Find the A record, its TTL and the authoritative servers.
2. Run `curl -v https://example.com`. Identify the TLS handshake, request headers, response status and headers.
3. Explain the URL flow out loud in under 90 seconds. Time yourself.

## Check yourself
<details><summary>Why does HTTPS add latency on the first request but less afterwards?</summary>
The TCP and TLS handshakes each cost round trips. Keep-alive and connection pooling reuse the connection, and TLS session resumption skips most of the handshake on later connections.
</details>

<details><summary>Why is DNS-based load balancing considered coarse?</summary>
Clients and resolvers cache answers for the TTL (and sometimes ignore it). So traffic can't shift instantly, and DNS can't see server health or load.
</details>

<details><summary>Which status code should a rate limiter return?</summary>
429 Too Many Requests, ideally with a `Retry-After` header.
</details>

## Read more
- System Design Primer: "Domain name system", "TCP", "UDP", "HTTP"
- MDN (Mozilla Developer Network): "An overview of HTTP"
