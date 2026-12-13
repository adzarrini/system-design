# Day 16: Reliability Patterns

**Week 3: Distributed systems patterns · ~75 min**

## Why it matters
In a distributed system, something is always failing: a slow dependency, a dropped packet, a crashed pod. Senior engineers design for failure from the start. These patterns are the "how does it hold up when X fails" part of every interview's deep dive.

## Learn

### 1. Timeouts
- **Every network call needs a timeout.** A call without one can hang forever and tie up threads until the whole service stalls.
- **Base the value on the dependency's latency,** usually slightly above its p99 (99th percentile, the time 99% of requests finish within).
- **Set an overall time budget** across a chain of calls: if the user-facing request has 2 s, downstream calls can't each take 2 s.

### 2. Retries, done right
- **Only retry transient failures:** timeouts, 503, 429. Never retry a 400, because it will fail again.
- **Exponential backoff:** wait 100 ms (milliseconds), 200 ms, 400 ms, 800 ms, and so on.
- **Jitter:** add randomness to each wait.
  - **Why:** without it, every client retries at the same moments and hits the recovering service at once (a "thundering herd").
  - **Example:** `sleep(random(0, base * 2^attempt))`.
- **Cap the attempts,** for example 3–5.
- **Retry at one layer only:**
  - **Why:** if the app, client library and load balancer each retry 3 times, one failure becomes 27 calls.
- **Only retry idempotent operations,** or make them idempotent with idempotency keys (Day 5).

### 3. Circuit breaker
**Why:** stops calling a dependency that's failing, so it has time to recover and your own threads aren't wasted.

**Three states:**
- **Closed:**
  - **Behavior:** normal; calls go through, and failures are counted.
  - **Trigger:** when the failure rate passes a threshold, switch to Open.
- **Open:**
  - **Behavior:** fail fast and don't call the dependency. Return a fallback or an error.
  - **Trigger:** after a cool-down, switch to Half-open.
- **Half-open:**
  - **Behavior:** let a few trial requests through.
  - **Trigger:** if they succeed, switch to Closed; if they fail, back to Open.

**Libraries:** Resilience4j (Java), and Envoy/Istio at the infrastructure level.

### 4. Bulkheads and load shedding
- **Bulkhead:**
  - Separate resource pools (thread pools, connection pools) for each dependency.
  - A slow recommendation service can't use up the threads that checkout needs.
- **Load shedding:**
  - When overloaded, reject some requests early (for example with 503) instead of slowing down for everyone.
  - Drop low-priority traffic first.
- **Rate limiting:**
  - Protect services from abusive or runaway clients (Day 17).

### 5. Graceful degradation and fallbacks
- **If recommendations are down:** show popular items instead of an error page.
- **If the cache is down:** serve from the database with stricter rate limits.
- **Serve stale data:** a cached value from a few minutes ago is often better than an error.
- **Feature flags:** let you switch off expensive features during incidents.

### 6. Redundancy and failure domains
- **Avoid single points of failure:** at least 2 of everything, spread across **availability zones**.
- **Multi-region:**
  - **Active-passive:** a standby region takes over during failover.
  - **Active-active:** both regions serve traffic. Better, but requires handling data conflicts.
- **Health checks:**
  - **Liveness:** is the process alive?
  - **Readiness:** can it serve traffic yet?

### 7. Idempotency everywhere
- **Retries cause duplicates.** Retries, at-least-once queues and client refreshes all mean the same request can arrive twice.
- **Fixes:**
  - Idempotency keys on APIs (Application Programming Interfaces).
  - Deduplication in consumers.
  - Natural idempotency: "set" rather than "increment", and upserts.

### 8. Testing for failure
- **Chaos engineering:** kill instances and add latency in a controlled way to prove the system survives (Netflix's Chaos Monkey).
- **Load tests:** find the breaking point before your users do.

## Interview angle
In your deep dive, walk through a failure:

> "If the payment provider times out, we retry twice with exponential backoff and jitter, using the same idempotency key so it's safe. If it keeps failing, the circuit breaker opens, we queue the payment for later processing, and the user sees 'processing'."

That one sentence shows timeouts, retries, idempotency, circuit breakers and graceful degradation.

## Exercise
1. Write a Python `retry` decorator with exponential backoff, jitter, a maximum attempt count, and a list of retryable exceptions.
2. Write a simple circuit breaker class with the three states and the transitions above.
3. Scenario: your checkout service calls inventory, pricing, recommendations and payment. Recommendations gets slow (5 s responses). What happens without protections? List the protections you'd add to each call.

<details><summary>Answer sketch for 3</summary>

Without protections, checkout threads block on recommendations, the thread pool runs out, and checkout fails entirely (a cascading failure). Fixes: a short timeout plus a fallback (no recommendations) for recommendations, a separate thread pool (bulkhead), and a circuit breaker. Payment gets retries with idempotency keys and a longer timeout.
</details>

## Check yourself
<details><summary>Why add jitter to backoff?</summary>
Without it, all clients that failed together retry at the same moments, producing synchronized spikes that keep the recovering service overloaded.
</details>

<details><summary>What problem does a circuit breaker solve that retries don't?</summary>
Retries add load to a failing service. A circuit breaker stops calls entirely for a while, giving the dependency room to recover and making callers fail fast instead of piling up threads.
</details>

## Read more
- AWS (Amazon Web Services) Builders' Library: "Timeouts, retries, and backoff with jitter"
- Michael Nygard, *Release It!* (the book that popularized circuit breakers and bulkheads)
