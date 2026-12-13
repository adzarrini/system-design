# Day 7: Week 1 Review and Mini Design: Pastebin

**Week 1: Building blocks · ~2 hours (weekend)**

## Why it matters
This is your first full design. Pastebin is small enough to finish in one session, yet it uses almost everything from this week: APIs (Application Programming Interfaces), estimates, storage, caching, CDNs (Content Delivery Networks) and load balancing.

## Part 1: Quick review (20 min)
Answer out loud without notes, then check the lesson if you get stuck:
1. What are the six steps when you type a URL (Uniform Resource Locator)? (Day 1)
2. L4 (Layer 4) vs L7 (Layer 7) load balancer: what can L7 do that L4 can't? (Day 2)
3. Cache-aside vs write-through: when would you choose each? (Day 3)
4. Why use presigned URLs for uploads? (Day 4)
5. How does an idempotency key work? (Day 5)
6. How many seconds in a day, rounded? What's a memory read vs an SSD (Solid-State Drive) read? (Day 6)

## Part 2: Design Pastebin (60–75 min)
Spend 40 minutes on your own design before reading the reference.

### The problem
Users paste text and get a short URL. Anyone with the URL can view the paste. Pastes can expire.

### Work through these steps
1. **Requirements**
   - **Functional:** create a paste (with optional expiry), read a paste by URL, optional custom alias.
   - **Non-functional:** reads must be fast; high availability; pastes are immutable; the read:write ratio is about 10:1.
2. **Estimates:** assume 1M new pastes a day, 10 KB (kilobytes) average, a 10:1 read ratio, and 5-year retention.
3. **API:** endpoints and their responses.
4. **Data model:** what goes in a database, and what goes in object storage?
5. **High-level design:** draw it.
6. **Deep dives:**
   - How do you generate short keys?
   - How do you expire pastes?
   - How do you handle a paste that goes viral?

### Reference design (read after your attempt)
<details><summary>Show reference</summary>

**Estimates**
- Writes: 1M ÷ 100K ≈ **10/sec**. Reads: **~100/sec** (peak ~300).
- Storage: 1M × 10 KB = 10 GB/day ≈ 3.6 TB/year ≈ **18 TB (terabytes) over 5 years**.
- **Conclusion:** the traffic is low; the main problem is storage. That means object storage for the content and a small database for metadata.

**API**
```
POST /v1/pastes        {content, expires_in?, alias?} → 201 {key, url}
GET  /v1/pastes/{key}  → 200 {content, created_at, expires_at} | 404
```

**Data model**
- **Metadata table:** `key (PK), s3_path, created_at, expires_at, owner_id?`
- **Content:** in S3 (Simple Storage Service) at `pastes/{key}`. Storing content separately keeps the database small and cheap.

**Key generation**
- **Option A: random.** Base62-encode 7 random characters (62⁷ ≈ 3.5 trillion keys). On a collision, retry; the unique constraint in the database catches duplicates.
- **Option B: counter.** Take a sequence number and base62-encode it. Simple and collision-free, but keys are predictable and the counter must be coordinated (preallocate ranges per server).
- Random keys are fine at this scale.

**Architecture**
```
Client → LB → stateless API servers → Metadata DB (Postgres, with a read replica)
                              ↓
                           S3 (content) ← CDN for GET of popular pastes
                              ↑
                     Redis cache for hot paste metadata + content
```

**Expiry**
- **On read:** if `expires_at` has passed, return 404 (a "lazy" check).
- **Cleanup job:** a background job periodically deletes expired rows and their S3 objects.
- **S3 lifecycle rules** can act as a safety net.

**A paste goes viral**
- **Pastes never change**, so they're perfect to cache.
- **Use the CDN:** serve GETs through it with a long `max-age`.
- **Use Redis** for metadata.
- **No invalidation needed:** there are no updates. When a paste is deleted or expires, purge the CDN copy or let its TTL (Time To Live) expire.
</details>

## Part 3: Reflect (10 min)
Write down:
- **What you forgot:** for example, expiry cleanup or the custom alias collision.
- **Where you spent too long:** this tells you what to practice.
- **One trade-off you can explain well**, such as random vs counter keys.

## Check yourself
<details><summary>Why store paste content in S3 instead of the database?</summary>
18 TB of mostly cold text is cheaper and simpler in object storage. Keeping only small metadata rows in the database keeps it fast, easy to back up and easy to replicate.
</details>

<details><summary>Why are immutable objects so easy to cache?</summary>
They never change, so there's no invalidation problem. You can cache them anywhere (CDN, Redis, browser) for a long time.
</details>
