# Day 23: Design a Distributed Rate Limiter

**Week 4: Interview practice · ~90 min**

Review Day 17 first if the algorithms are fuzzy. Then take **40 minutes** to design it yourself before reading the reference.

## The problem
Design a rate limiter for a public API (Application Programming Interface) served by hundreds of API servers. Limits differ by customer tier and endpoint, for example 100 requests/min on the free tier and 10,000/min on enterprise. It must add very little latency.

---

## Reference design
<details><summary>Show reference (after your attempt)</summary>

### 1. Requirements
- **Functional:**
  - Limit requests per key: API key, user, or IP (Internet Protocol) address.
  - Rules configured per tier and per endpoint.
  - Return 429 with headers when a client is over its limit.
- **Non-functional:**
  - **Fast:** under ~2 ms (milliseconds) added per request.
  - **Accurate across all servers.**
  - **Highly available:** the rate limiter must never take the API down.
  - **Scales** to about 1M requests/sec.

### 2. Where it runs
- **Option A, in the API gateway or as middleware** in each service, checking a shared store. This is the most common choice.
- **Option B, a separate rate-limit service:** adds a network hop per request.
- **Option C, client-side:** can't be trusted.
- **Choose A:** middleware in the gateway, with Redis as the shared store.

### 3. Rules
```yaml
- tier: free
  endpoint: "*"
  limit: 100
  window: 60s
- tier: free
  endpoint: "POST /v1/payments"
  limit: 10
  window: 60s
```
- **Storage:** keep rules in a config store or database.
- **Caching:** each gateway caches the rules in memory and refreshes them periodically or when notified of a change.

### 4. Algorithm and storage
- **Algorithm:**
  - **Token bucket** to allow short bursts.
  - **Or a sliding window counter** for close-to-exact limits with little memory.
- **Storage:**
  - Use **Redis**, because it's fast and its operations are atomic.
  - Use the key `rl:{api_key}:{endpoint}`.
- **Making each check atomic:**
  - A plain read-then-write has a race: two servers both read 99 and both allow the request.
  - Run the logic in a **Lua script** on Redis, which executes atomically.
  - Example (sliding window counter):
    ```
    current = INCR rl:{key}:{window_start}
    if current == 1: EXPIRE ... 2*window
    prev = GET rl:{key}:{prev_window_start}
    estimated = current + prev * (1 - elapsed/window)
    return estimated <= limit
    ```

### 5. High-level design
```
Client → LB → API Gateway [rate limit middleware]
                 │  rules cached in memory
                 ├──► Redis Cluster (sharded by key, replicated)
                 │       allowed? → forward to backend service
                 └──     denied?  → 429 + X-RateLimit-* + Retry-After
Rules DB/config ──(push or poll)──► gateways
```

### 6. Deep dives
- **Scaling Redis:**
  - Shard keys across a Redis Cluster (consistent hashing by key).
  - Add replicas for failover.
  - 1M checks/sec is about 10 shards at ~100K operations/sec each.
- **Latency:**
  - One round trip to Redis in the same availability zone takes ~0.5 ms.
  - Pipelining helps further.
  - Keep Redis close to the gateways.
- **If Redis is down:**
  - **Fail open** (allow requests) for most APIs, because availability matters more.
  - **Fail closed** for sensitive endpoints such as login or payment creation.
  - **Fallback:** a local in-memory limiter per gateway, with the limit divided by the number of gateways.
- **Hot keys:** one enterprise customer sends 50K req/sec to a single Redis key.
  - **Fix:** split the counter into several subkeys, or keep a local token budget on each gateway that syncs to Redis periodically.
- **Multi-region:**
  - **Option 1:** separate limits per region. Simple, but a client can use the limit in each region.
  - **Option 2:** sync counts between regions asynchronously. Approximate is usually acceptable.
- **Response headers:**
  - `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`, and `Retry-After` on 429.
- **Observability:**
  - Track 429s by customer and endpoint, plus Redis latency.
  - Alert on sudden spikes, which may mean an attack or a broken client.

</details>

---

## Follow-up questions
1. Why not keep counters in each API server's memory?
2. How do you rate-limit by IP address safely when many users share one IP, as behind a corporate NAT (Network Address Translation)?
3. How would you apply a "1,000 requests per day" quota in addition to the per-minute limit?
4. How would you protect a downstream service that can handle only 500 req/sec in total, across all customers?

<details><summary>Answer sketches</summary>

1. Requests spread across hundreds of servers, so each sees only a fraction and the global limit isn't enforced. Local counters work only as a fallback, or with the limit divided by the server count.
2. Prefer API keys or user IDs (identifiers); use IP only for unauthenticated traffic, with higher limits. Combine with other signals.
3. A second counter with a daily window. Check both; reject if either is exceeded.
4. A global limiter (token bucket) on that dependency, plus a queue with leaky-bucket draining. Per-customer limits alone don't protect it.
</details>

## Reflect
Write down what you missed and one trade-off you explained well.
