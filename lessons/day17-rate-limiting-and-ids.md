# Day 17: Rate Limiting and Unique ID Generation

**Week 3: Distributed systems patterns · ~75 min**

## Why it matters
Both are standard interview questions on their own, and both show up as parts of bigger designs. Today covers the algorithms; Day 23 builds a full distributed rate limiter.

## Part A: Rate limiting

### Why limit
- **Protect services:** overload, abuse, DDoS (Distributed Denial of Service) attacks, runaway scripts.
- **Fairness:** one client can't use all the capacity.
- **Cost control:** expensive downstream calls such as LLM (Large Language Model) APIs (Application Programming Interfaces).
- **Business tiers:** for example, free = 100 requests/min, paid = 10K requests/min.

### The algorithms
**Token bucket** (the most common)
- **How it works:**
  - A bucket holds up to `capacity` tokens and refills at `rate` tokens/sec.
  - Each request takes one token. If the bucket is empty, reject the request.
- **Allows bursts:** up to `capacity` at once, while averaging `rate` over time.
- **Used by:** AWS (Amazon Web Services), Stripe.
- **Implementation:** store `tokens` and `last_refill_time`. On each request, add `elapsed × rate` tokens (up to the capacity), then try to take one.

**Leaky bucket**
- **How it works:** requests enter a queue that drains at a fixed rate.
- **Effect:** smooths output to a constant rate.
- **Good for:** protecting a downstream service that needs steady traffic.

**Fixed window counter**
- **How it works:** count requests per calendar window (for example, per minute, with a key like `user:12:minute`).
- **Pros:** very simple, one counter.
- **Cons:** a burst at window edges. 100 requests at 0:59 plus 100 at 1:00 means 200 in 2 seconds.

**Sliding window log**
- **How it works:** store a timestamp for each request and count those within the last 60 s.
- **Pros:** exact.
- **Cons:** memory grows with traffic.

**Sliding window counter**
- **How it works:** combine the current and previous window counts, weighting the previous one by how much of it still overlaps.
- **Example:** `count = current + previous × (1 − elapsed_fraction)`.
- **Pros:** close to exact, with only 2 counters. A good default choice.

| Algorithm | Memory | Accuracy | Allows bursts |
|---|---|---|---|
| Token bucket | Small | Good | Yes, controlled |
| Leaky bucket | Queue | Good | No, smooths them |
| Fixed window | 1 counter | Edge spikes | Yes, at boundaries |
| Sliding log | Per request | Exact | No |
| Sliding counter | 2 counters | Approximate | Minimal |

### Where to enforce
- **API gateway or load balancer:** catches traffic before it reaches your services.
- **Middleware in each service:** for limits that depend on business logic.
- **Distributed:** many API servers share counters in **Redis**.
  - Use `INCR` + `EXPIRE` for counters.
  - Use a Lua script for atomic token-bucket updates.

### How the client finds out
- **Return `429 Too Many Requests`** with a `Retry-After` header.
- **Include limit headers:** `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.

## Part B: Unique ID generation

### The problem
- **Why not database auto-increment?**
  - It doesn't work across many shards or many writers.
  - It creates a single bottleneck.
  - It reveals business volume (order #1043 means you've had about 1,043 orders).
- **What a distributed system needs:** IDs (identifiers) that are unique without coordination, and ideally roughly ordered by time.

### Options
**UUID (Universally Unique Identifier) v4** (128-bit random)
- **Pros:** no coordination; collisions are practically impossible.
- **Cons:**
  - Large (16 bytes).
  - Not sortable.
  - Random inserts fragment B-tree indexes and slow down writes.

**UUID v7 / ULID (Universally Unique Lexicographically Sortable Identifier)** (time-ordered UUIDs)
- **Format:** a timestamp prefix followed by random bits.
- **Pros:**
  - Sortable by creation time.
  - Index-friendly.
  - Still needs no coordination.
- **The modern default for many systems.**

**Snowflake** (Twitter): 64-bit integers
```
| 1 bit sign | 41 bits timestamp (ms) | 10 bits machine ID | 12 bits sequence |
```
- **Capacity:**
  - 41 bits of milliseconds ≈ 69 years from a custom start date.
  - 1,024 machines, each generating 4,096 IDs per millisecond.
- **Pros:** small (fits in a `long`), roughly time-sorted, no coordination per ID.
- **Cons:**
  - Needs unique machine IDs, assigned through config or ZooKeeper.
  - Sensitive to clock skew: if the clock goes backwards, refuse to generate IDs until it catches up.

**Ticket server or preallocated ranges**
- **How it works:** a central service hands out blocks of IDs (for example 1–10,000 to server A).
- **Pros:** simple, compact, sequential within each block.
- **Cons:** the central service must be highly available.

**Short IDs for URLs (Uniform Resource Locators):** base62-encode a number (a–z, A–Z, 0–9). Seven characters give 3.5 trillion combinations (Day 22).

## Interview angle
- **For rate limiting:** name the algorithm (token bucket), where it runs (the API gateway, with counters in Redis), and what the client gets back (429 with `Retry-After`).
- **For IDs:** "Snowflake-style 64-bit IDs, or UUIDv7 (Universally Unique Identifier, version 7). They're time-sortable, so they work well as primary keys, and they need no coordination."

## Exercise
1. Implement a token bucket class in Python: `allow(user_id) -> bool`.
2. Implement a sliding window counter, and test it against the fixed-window edge case.
3. Implement a Snowflake ID generator with a machine ID, a sequence, and handling for the clock moving backwards.
4. How would you rate-limit across 20 API servers? What happens if Redis is unavailable: fail open (allow all) or fail closed (deny all)? Justify your answer for a public API versus a login endpoint.

## Check yourself
<details><summary>What's the edge problem with fixed windows?</summary>
A client can send the full limit at the end of one window and again at the start of the next, getting up to twice the limit in a short span.
</details>

<details><summary>Why are random UUIDv4 (Universally Unique Identifier, version 4) primary keys bad for B-tree indexes?</summary>
Inserts land at random places in the index, causing page splits and poor cache locality. Time-ordered IDs append near the end of the index instead.
</details>

## Read more
- Alex Xu Vol. 1, Ch. 4 (rate limiter) and Ch. 7 (unique ID generator)
- Stripe blog: "Scaling your API with rate limiters"
