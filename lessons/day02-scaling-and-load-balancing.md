# Day 2: Scaling Basics and Load Balancing

**Week 1: Building blocks · ~75 min**

## Why it matters
Almost every design question ends with "now make it handle 100x the traffic." Scaling out behind a load balancer is the first move every time.

## Learn

### 1. Vertical vs horizontal scaling
| | Vertical (scale up) | Horizontal (scale out) |
|---|---|---|
| How | Bigger machine (more CPU [Central Processing Unit], RAM [Random Access Memory]) | More machines |
| Pros | Simple, no code changes | Near-unlimited, fault tolerant |
| Cons | Hard ceiling, single point of failure, expensive at the top end | Needs stateless services, load balancing, distributed data |

Start vertical while it's cheap, and go horizontal when you need scale or redundancy.

### 2. Stateless services
- **To scale out, app servers must be stateless:** any server can handle any request.
- **Move state out of the server:**
  - **Sessions:** to Redis or signed tokens (JWT: JSON Web Token)
  - **Files:** to object storage (S3: Simple Storage Service)
  - **Data:** to the database
- **Sticky sessions** (always send a user to the same server) are a workaround. They hurt balancing and failover.

### 3. Load balancers
A load balancer spreads requests across servers, removes unhealthy ones, and gives clients one stable address.

**Layer 4 vs Layer 7:**
| | L4 (Layer 4, transport) | L7 (Layer 7, application) |
|---|---|---|
| Sees | IP (Internet Protocol) and port | Full HTTP (Hypertext Transfer Protocol): path, headers, cookies |
| Can do | Fast forwarding | Route `/api` vs `/images`, TLS (Transport Layer Security) termination, auth, rate limiting |
| Examples | AWS (Amazon Web Services) NLB (Network Load Balancer) | AWS ALB (Application Load Balancer), NGINX, Envoy |

**Algorithms:**
- **Round robin:** take turns. Simple, but ignores load.
- **Weighted round robin:** bigger servers get more requests.
- **Least connections:** good when request durations vary.
- **IP hash / consistent hashing:** the same client goes to the same server. Useful for caches (Day 11).

**Health checks:** the load balancer polls `/health` and stops routing to servers that fail.

**The LB (Load Balancer) itself must not be a single point of failure.** Run a pair (active-passive with a floating IP), or use a managed, distributed load balancer.

### 4. Availability math
- **Availability** = uptime ÷ total time.
  - 99.9% ("three nines") ≈ 8.8 hours of downtime a year.
  - 99.99% ≈ 53 minutes a year.
- **Components in series multiply:** two 99.9% services, both required, give 99.8%.
- **Redundant components in parallel:** 1 − (1 − 0.999)² = 99.9999%.
- This is why you put redundancy at every layer.

### 5. Autoscaling
- **What it does:** adds or removes instances based on metrics (CPU, queue depth, request rate).
- **Needs:** stateless servers, fast startup, and a warm-up period before new instances take full traffic.

## Interview angle
- **Draw the baseline early:** Client → DNS (Domain Name System) → Load balancer → App servers (stateless) → Cache → Database. You'll start almost every design from this picture.
- **Say "stateless app tier" out loud.** It signals you know how horizontal scaling works.
- **Remember the LB is a component too.** Mention its redundancy.

## Exercise
1. Draw the baseline architecture above from memory.
2. A single server handles 500 requests/sec at peak. You expect 12,000 peak RPS (Requests Per Second) and want to survive losing one availability zone out of three. How many servers? *(Hint: 24 servers handle the load; if one zone of three fails you lose a third, so you need 36.)*
3. Write one paragraph: where would you put sessions for a horizontally scaled login system, and why?

## Check yourself
<details><summary>When would you choose least-connections over round robin?</summary>
When request times vary a lot (some requests take 10 ms [milliseconds], others 5 s). Round robin would pile slow requests onto some servers.
</details>

<details><summary>Why can't you scale a service horizontally if it stores user sessions in memory?</summary>
The user's next request may land on a different server that doesn't have the session. You'd need sticky sessions (fragile) or shared session storage.
</details>

<details><summary>What's the availability of A (99.9%) → B (99.95%) in series?</summary>
0.999 × 0.9995 ≈ 99.85%.
</details>

## Read more
- System Design Primer: "Load balancer", "Horizontal scaling", "Availability in numbers"
- Alex Xu Vol. 1, Ch. 1: "Scale from zero to millions of users"
