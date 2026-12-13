# Day 3: Caching

**Week 1: Building blocks · ~75 min**

## Why it matters
Caching is the cheapest big performance win, and it shows up in nearly every design. You already have a strong story here: your thread-local cache cut per-job database queries by more than 99%.

## Learn

### 1. Where caches live
- **Client/browser:** HTTP (Hypertext Transfer Protocol) cache headers.
- **CDN (Content Delivery Network):** static files and cached responses near users (Day 4).
- **Application (in-process):** a HashMap or LRU (Least Recently Used) inside the server. Fastest, but each server has its own copy. *This is what you built.*
- **Distributed cache:** Redis or Memcached, shared by all app servers.
- **Database:** its own buffer pool and query cache.

### 2. Caching patterns
**Cache-aside (lazy loading):** the most common pattern.
```
read(key):
    value = cache.get(key)
    if value is None:
        value = db.read(key)
        cache.set(key, value, ttl)
    return value
```
- **Pros:** only caches what's actually read; if the cache goes down, the app still works (just slower).
- **Cons:** the first read is slow (a miss); data can go stale.

**Write-through:** write to the cache and the database together.
- **Pros:** the cache is always fresh.
- **Cons:** writes are slower; you cache data that may never be read.

**Write-back (write-behind):** write to the cache, then flush to the database asynchronously.
- **Pros:** very fast writes.
- **Cons:** you lose data if the cache dies before flushing.

**Read-through:** the cache library loads from the database on a miss. Same as cache-aside, but the cache does the work.

### 3. Eviction policies
- **LRU (least recently used):** the usual default.
- **LFU (least frequently used):** better when popularity is stable.
- **FIFO (First In, First Out), random:** simple, rarely the best choice.
- **TTL (Time To Live):** expire entries after a set time. It limits staleness no matter which eviction policy you use.

### 4. Invalidation: the hard part
- **TTL only:** simple, but readers see stale data until the entry expires.
- **Delete on write:** when the database changes, delete the cache key. The next read reloads it.
  - Prefer **delete** over **update**: it avoids races where an older value overwrites a newer one.
- **Event-driven:** publish change events (for example via Kafka) and let caches invalidate themselves.

### 5. Problems to know by name
- **Cache stampede (thundering herd):** a hot key expires and thousands of requests hit the database at once.
  - **Fixes:** request coalescing (one request reloads, the others wait), a lock per key, or refreshing before expiry.
- **Hot keys:** one key gets most of the traffic (a celebrity's profile).
  - **Fixes:** replicate the key across nodes, or add a small local cache in front.
- **Cache penetration:** repeated requests for keys that don't exist go straight to the database.
  - **Fixes:** cache the "not found" result, or use a Bloom filter.
- **Consistency:** a cache is a copy, so decide how stale is acceptable for each piece of data.

### 6. Redis basics
- **What it is:** an in-memory key-value store with data structures (strings, hashes, lists, sets, sorted sets).
- **Uses:** caching, sessions, leaderboards (sorted sets), rate limiting (counters with TTL), simple queues, distributed locks.
- **Persistence:** RDB (Redis Database) snapshots and the AOF (Append-Only File) log.
- **Scaling:** Redis Cluster shards across nodes; replicas provide failover.

## Your story
Prepare a two-minute version of your caching win:
- **Problem:** each masking job repeated the same database lookups.
- **Solution:** a thread-local in-memory cache.
- **Result:** more than 99% fewer queries per job.
- **Why thread-local:** no locking needed; data is scoped to the job.
- **Trade-offs:** memory per thread; staleness was acceptable because data didn't change mid-job.

## Exercise
1. Write cache-aside in Python with a dict and a TTL.
2. Implement an LRU cache with `collections.OrderedDict` (`move_to_end`, `popitem(last=False)`). This is a common coding question.
3. Design question: a product page gets 50,000 reads/sec and 10 writes/sec. Choose a caching pattern, TTL and invalidation strategy, and justify each.

## Check yourself
<details><summary>Why delete the cache key on write instead of updating it?</summary>
Two concurrent writers can update the cache in the wrong order and leave a stale value. Deleting forces the next reader to load the current value from the database.
</details>

<details><summary>What happens to a cache-aside system if Redis goes down?</summary>
Reads fall through to the database. The system still works but the database load jumps, which can overload it. That's why you protect the database with capacity headroom or rate limiting.
</details>

<details><summary>What is a cache stampede and one way to prevent it?</summary>
Many requests miss on the same expired hot key and all hit the database. Prevent it with a per-key lock or request coalescing, so one request reloads while the others wait.
</details>

## Read more
- System Design Primer: "Cache"
- AWS (Amazon Web Services) whitepaper: "Database Caching Strategies Using Redis"
