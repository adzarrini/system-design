# Day 22: Design a URL Shortener

**Week 4: Interview practice · ~90 min**

## How to use the Week 4 lessons
1. **Read only "The problem"** and set a timer for **40 minutes**.
2. **Design it yourself** using the Day 21 framework, on paper or in Excalidraw. Talk out loud.
3. **Then read the reference** and note what you missed.
4. **Answer the follow-up questions** at the end.

## The problem
Design a service like bit.ly. Users submit a long URL (Uniform Resource Locator) and get a short one, such as `sho.rt/aB3xK9p`. Visiting the short URL redirects to the original.

---

## Reference design
<details><summary>Show reference (after your attempt)</summary>

### 1. Requirements
- **Functional:**
  - Shorten a URL.
  - Redirect a short URL to its original.
  - Optional: a custom alias, expiry, and click analytics.
- **Non-functional:**
  - Redirects must be very fast (<50 ms [milliseconds]) and highly available.
  - Short codes must be unique and hard to guess.
  - Very read-heavy (100:1).

### 2. Estimates
- **Writes:** 100M new URLs/month ≈ **40/sec**.
- **Reads:** ≈ **4,000/sec**, peak ~10K.
- **Storage:** 100M × 12 months × 5 years = 6B URLs × 500 B ≈ **3 TB (terabytes)**.
- **Conclusion:** storage and write load are modest; **the redirect read path is what matters.**

### 3. API
```
POST /v1/urls     {long_url, custom_alias?, expires_at?} → 201 {short_url}
GET  /{code}      → 301/302 redirect to long_url
```
- **301 (permanent):** browsers cache the redirect, so you get less load but lose analytics on repeat clicks.
- **302 (temporary):** every click reaches you, so analytics work.
- **Choose 302 if analytics matter.**

### 4. Data model
`urls(code PK, long_url, user_id, created_at, expires_at)`
- Every lookup is by `code`, so a key-value store or a simple relational table works.
- **DynamoDB/Cassandra:** easy to scale to billions of rows.
- **Postgres:** fine at 3 TB if sharded by code.

### 5. Generating the code
- **Length:** base62 with 7 characters gives 62⁷ ≈ **3.5 trillion** codes, plenty for 6B URLs.
- **Option A, hash the URL:** take the first 7 characters of `base62(md5(long_url))`.
  - **Pros:** the same URL always gets the same code.
  - **Cons:** collisions need handling (append a salt and retry).
- **Option B, a counter with base62:**
  - Each server gets an ID (identifier) **range** from a coordinator (ZooKeeper or a ticket server).
  - **Pros:** no collisions, and no coordination for each new URL.
  - **Cons:** predictable codes.
  - **Fix:** mix the numbers with a reversible function before encoding.
- **Option C, random with a uniqueness check:**
  - Generate 7 random characters and insert with a unique constraint; retry on conflict.
  - Simple, and collisions are rare while the space is mostly empty.
- **Good answer:** Option B (preallocated ranges), or C at this scale. State the trade-offs.

### 6. High-level design
```
Client → CDN/edge (optional cache of hot redirects)
       → LB → Redirect service (stateless) → Redis cache (code → long_url)
                                           → KV store / sharded DB
       → LB → Write service → ID range allocator → DB
Click events → Kafka → analytics consumers → analytics DB
```

### 7. Deep dives
- **Caching the read path:**
  - URLs never change, so caching is easy.
  - Cache-aside in Redis with an LRU (Least Recently Used) policy, plus caching the "not found" result to block scans of random codes.
  - About 20% of daily hot URLs × 500 B is only a few GB (gigabytes).
- **Analytics:**
  - Don't write to a database during the redirect.
  - Send a click event to Kafka asynchronously, and let consumers aggregate counts (per minute, per country) into an analytics database.
  - Keep the redirect fast.
- **Custom aliases:**
  - Insert with a unique constraint; return 409 if taken.
  - Reserve words like `api` and `admin`.
- **Expiry:**
  - Check on read; return 404 or 410 when expired.
  - A cleanup job deletes expired rows.
- **Abuse:**
  - Rate-limit creation.
  - Check against malware and phishing lists before shortening.
- **Availability:** replicate the store across availability zones, and keep the stateless services in several zones.

</details>

---

## Follow-up questions
1. A link goes viral (1M clicks/minute). What protects the database?
2. How would you support "same long URL → same short URL" for each user?
3. What changes if analytics must be exactly accurate for billing?
4. How would you shard the URL table, and by what key?

<details><summary>Answer sketches</summary>

1. Redis cache, CDN/edge caching of the redirect, and request coalescing on a cache miss. The database barely sees the traffic.
2. A secondary index or table on `(user_id, hash(long_url))`. Look it up before creating a new code.
3. Deduplicated events with event IDs and idempotent aggregation. Keep raw events for reconciliation.
4. Hash of `code`. Every lookup is by code, so lookups hit one shard and load is even.
</details>

## Reflect
Write down: what you missed, where the time went, and one trade-off you explained well.
