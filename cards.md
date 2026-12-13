# Flashcards

Format: a `## Day N` heading, then cards as `Q:` and `A:` lines. An answer can run over several lines; lines starting with `- ` show as bullets. `code` and **bold** work.
After editing, run `python3 build.py`.

## Day 1: How the Web Works
Q: What are the steps when you type a URL into a browser?
A: DNS lookup → TCP handshake → TLS handshake → HTTP request → server processing (load balancer, app, cache, DB) → HTTP response. Then the browser fetches assets, often from a CDN.

Q: What does a DNS TTL control, and what's the trade-off?
A: How long resolvers cache the answer. Low TTL: faster failover, more DNS traffic. High TTL: less traffic, slower to change.

Q: TCP vs UDP?
A: TCP: connection, reliable, ordered, congestion control (HTTP, databases). UDP: no connection or guarantees, lower latency (video calls, gaming, DNS, QUIC).

Q: Which HTTP methods are idempotent?
A: GET, PUT, DELETE (also HEAD, OPTIONS). POST is not, which is why payment APIs add idempotency keys.

Q: What did HTTP/2 add over HTTP/1.1, and HTTP/3 over HTTP/2?
A: HTTP/2: many requests multiplexed over one TCP connection, plus header compression. HTTP/3: runs on QUIC (UDP), so one lost packet doesn't stall the other streams.

Q: Name 3 ways to push real-time updates to a client.
A: WebSockets (two-way), Server-Sent Events (server → client stream), long polling.

Q: 502 vs 503 vs 504?
A: 502 Bad Gateway: the upstream sent an invalid response. 503 Service Unavailable: overloaded or down. 504 Gateway Timeout: the upstream didn't answer in time.

## Day 2: Scaling and Load Balancing
Q: Vertical vs horizontal scaling?
A: Vertical: a bigger machine. Simple, but has a ceiling and is a single point of failure. Horizontal: more machines. Near-unlimited and fault tolerant, but needs stateless services and load balancing.

Q: Why must app servers be stateless to scale out, and where does the state go?
A: Any server must be able to handle any request.
- Sessions → Redis or signed tokens (JWT)
- Files → S3
- Data → the database

Q: L4 vs L7 load balancer?
A: L4 sees only IP and port, and forwards fast. L7 sees HTTP (path, headers, cookies), so it can route by path, terminate TLS, authenticate and rate-limit.

Q: When is least-connections better than round robin?
A: When request durations vary a lot. Round robin piles slow requests onto some servers.

Q: Availability of two 99.9% services in series? In parallel (redundant)?
A: Series: 0.999 × 0.999 ≈ 99.8%. Parallel: 1 − 0.001² = 99.9999%.

Q: Downtime per year at 99.9% and at 99.99%?
A: About 8.8 hours and about 53 minutes.

## Day 3: Caching
Q: How does cache-aside work?
A: Read the cache. On a miss, read the DB, store the value in the cache with a TTL, and return it. If the cache is down, the app still works, just slower.

Q: Write-through vs write-back?
A: Write-through: write the cache and DB together. Always fresh, slower writes. Write-back: write the cache, flush to the DB later. Fast writes, but data is lost if the cache dies first.

Q: Why delete a cache key on write instead of updating it?
A: Concurrent updates can land out of order and leave a stale value. Deleting forces the next read to load the current value.

Q: What's a cache stampede, and how do you prevent it?
A: A hot key expires and many requests hit the DB at once. Prevent it with a per-key lock or request coalescing, early refresh, or randomized TTLs.

Q: What's cache penetration, and the fix?
A: Requests for keys that don't exist always miss and hit the DB. Cache the "not found" result, or use a Bloom filter.

Q: Your caching story in one line?
A: A thread-local in-memory cache replaced repeated lookups in masking jobs, cutting per-job DB queries by more than 99%. No locking needed, because the data was scoped to the job.

## Day 4: CDNs and Storage
Q: Pull CDN vs push CDN?
A: Pull: the edge fetches from your origin on the first miss. Easy to set up. Push: you upload content ahead of time. Good for large files that rarely change.

Q: How do versioned filenames avoid CDN purges?
A: A changed file gets a new URL (`app.3f9a.js`), so old copies are never requested again and you can cache forever.

Q: Block vs file vs object storage?
A: Block: a raw disk for one machine (databases). File: a shared filesystem (NFS, EFS). Object: flat buckets over HTTP (S3) for media, backups and logs.

Q: Why use presigned URLs for uploads?
A: The client uploads straight to S3, keeping big files off your app servers, while your API still controls who can upload what.

Q: What's the standard pattern for user uploads?
A: The API creates a pending record and returns a presigned URL → the client uploads to S3 → an S3 event goes on a queue → a worker processes the file and marks it ready → reads are served through a CDN.

Q: RPO vs RTO?
A: RPO: how much data you can afford to lose (time since the last backup). RTO: how quickly you must be back up.

## Day 5: API Design
Q: When would you choose REST, gRPC or GraphQL?
A: REST: public and CRUD APIs. gRPC: fast, typed service-to-service calls. GraphQL: complex frontends that need flexible field selection.

Q: Offset vs cursor pagination?
A: Offset is simple, but slow on deep pages and unstable when data changes. Cursor (`WHERE id > last_id`) is fast and stable; use it for feeds and large lists.

Q: How do idempotency keys work?
A: The client sends a unique key. The server stores key → result atomically with the operation (unique constraint). A retry with the same key returns the stored result instead of running again.

Q: What should an API return for slow work?
A: `202 Accepted` with a job ID. The client polls `GET /jobs/{id}` or receives a webhook.

## Day 6: Estimation
Q: Memory read vs SSD random read vs a US coast-to-coast round trip?
A: About 100 ns vs 100 µs vs 70 ms.

Q: Seconds in a day, for quick math?
A: About 100,000 (actually 86,400).

Q: How do you estimate QPS?
A: DAU × actions per user per day ÷ 100,000. Peak ≈ 2–3× the average.

Q: 2¹⁰, 2²⁰, 2³⁰, 2⁴⁰?
A: About a thousand (KB), a million (MB), a billion (GB), a trillion (TB).

Q: Rough capacity of one app server, one relational DB, and Redis?
A: App server: 1K–10K simple requests/sec. Relational DB: thousands of writes/sec, tens of thousands of reads/sec. Redis: 100K+ operations/sec.

Q: The estimation recipe?
A: DAU → QPS (and peak) → read:write ratio → storage (× retention × replication) → bandwidth → cache memory (80/20 rule). End with a design decision.

## Day 7: Pastebin
Q: Pastebin: where does paste content go, and why?
A: Object storage (S3), with metadata in a DB. It's cheaper for terabytes of cold text, and it keeps the DB small.

Q: Random vs counter-based short keys?
A: Random: no coordination; retry on rare collisions. Counter + base62: no collisions, but predictable and needs coordinated ID ranges.

Q: Why are immutable objects easy to cache?
A: They never change, so there's no invalidation. You can cache them anywhere (CDN, Redis, browser) for a long time.

Q: How do you expire data cheaply?
A: Check expiry on read, run a periodic cleanup job, and use S3 lifecycle rules as a safety net.

## Day 8: SQL vs NoSQL
Q: When should you choose a relational database?
A: When you need transactions, joins, constraints or flexible queries, and the data fits on one primary with replicas, or shards by an obvious key.

Q: Name the NoSQL families, with an example of each.
A: Key-value (Redis), document (MongoDB), wide-column (HBase, Cassandra), graph (Neo4j), search (Elasticsearch), time series (InfluxDB).

Q: The main rule for wide-column schema design?
A: Design around your queries. The row key decides performance, and duplicating data across tables is normal.

Q: Why are sequential row keys bad in HBase?
A: All writes land in the last region, on one RegionServer, creating a hot spot. Salt, hash or reverse the key.

Q: What is polyglot persistence?
A: Using different stores for different needs in one system, e.g. Postgres for orders, Redis for sessions, S3 for media, Elasticsearch for search.

## Day 9: Indexing and Storage Engines
Q: B-tree vs LSM tree?
A: B-tree: updates pages in place; fast, predictable reads (Postgres, MySQL). LSM: appends to a memtable, flushes to SSTables and compacts them; fast writes (HBase, Cassandra).

Q: What's the LSM write path?
A: Write-ahead log → memtable (HBase: MemStore) → flush to an immutable SSTable (HBase: HFile) → background compaction.

Q: What does a Bloom filter tell you?
A: "Definitely not present" or "maybe present". No false negatives. LSM stores use it to skip files.

Q: What's the leftmost-prefix rule?
A: An index on `(a, b)` helps queries on `a`, or on `a` and `b`, but not on `b` alone.

Q: What's a covering index?
A: An index that holds every column the query needs, so the table itself is never read.

Q: What does adding an index cost?
A: Reads get faster, but writes get slower (every write updates the index), and it uses extra storage.

## Day 10: Replication
Q: Synchronous vs asynchronous replication?
A: Sync: no data loss if the leader fails, but higher latency, and a slow follower blocks writes. Async: fast, but recent writes can be lost.

Q: What's a read-your-writes problem, and the fix?
A: A user writes, then reads stale data from a lagging replica. Fix: read the user's own data from the leader for a while, or from a replica that has caught up.

Q: What's split brain, and the fix?
A: Two nodes both act as leader. Fix: consensus-based leader election plus fencing tokens, so the old leader's writes are rejected.

Q: The quorum rule for leaderless replication?
A: W + R > N guarantees every read overlaps a replica with the latest write (e.g. N=3, W=2, R=2).

Q: Multi-leader replication's main problem, and the ways to resolve it?
A: Write conflicts. Resolve with last-write-wins (loses data), merge functions or CRDTs, or let the app or user decide.

Q: Three ways leaderless stores repair stale replicas?
A: Read repair, Merkle-tree anti-entropy, and hinted handoff.

## Day 11: Partitioning and Sharding
Q: Range vs hash partitioning?
A: Range: efficient scans, but sequential keys create hot spots. Hash: even load, but range queries must hit every partition.

Q: Why is consistent hashing better than `hash mod N`?
A: Adding a node moves only about 1/N of the keys, instead of nearly all of them.

Q: What do virtual nodes do?
A: Each physical node owns many points on the ring, which evens out load and lets bigger machines take more keys.

Q: What makes a good shard key?
A: High cardinality, even load, and it matches the main query so most queries hit one shard.

Q: Local vs global secondary indexes?
A: Local: cheap writes, but reads must ask every shard. Global: reads go to one place, but writes are slower and often asynchronous.

Q: How do you handle a hot key on one shard?
A: Split it further (add a random suffix on writes), give it a dedicated shard, or put a cache in front.

## Day 12: Consistency and Transactions
Q: What does ACID stand for?
A: Atomicity, Consistency, Isolation, Durability.

Q: What's a lost update, and three fixes?
A: Two read-modify-write cycles overwrite each other. Fixes: an atomic update (`SET balance = balance + 10`), `SELECT ... FOR UPDATE`, or an optimistic version check.

Q: What's write skew?
A: Two transactions read overlapping data and each updates a different row, together breaking a rule. Prevent it with serializable isolation or explicit locks.

Q: Optimistic vs pessimistic locking?
A: Pessimistic: lock first; good under high contention. Optimistic: check a version on write and retry on conflict; good when conflicts are rare.

Q: Why avoid two-phase commit at scale, and what do you use instead?
A: It blocks: participants hold locks if the coordinator dies. Use sagas with compensating actions, plus idempotency.

Q: What's the transactional outbox pattern?
A: Write the data change and an event row in the same local transaction; a separate process publishes the events. This avoids "the DB write succeeded but the publish failed."

Q: CAP vs PACELC?
A: CAP: during a network partition, choose consistency or availability. PACELC adds: otherwise, trade latency against consistency.

## Day 13: Consent Store Case Study
Q: How is your consent store story structured?
A: Context (30 s) → your role (owned the Apache HBase layer) → 2–3 key decisions with trade-offs → result → what you'd change. About 3 minutes in total.

Q: Why should a consent store favor consistency over availability?
A: Acting on a stale "granted" after someone revoked consent is a compliance violation. Refusing or delaying is safer.

Q: Three HBase strengths for a consent store?
A: Strongly consistent single-row operations, fast lookups by row key, and horizontally scalable writes.

## Day 14: Key-Value Store
Q: Core parts of a Dynamo-style key-value store?
A: Consistent hashing with virtual nodes, N replicas, R/W quorums, gossip for membership, hinted handoff, Merkle-tree anti-entropy, and an LSM storage engine.

Q: Last-write-wins vs vector clocks?
A: LWW: simple, but silently loses concurrent writes. Vector clocks: detect concurrent versions so the client can merge them.

Q: What's a gossip protocol used for?
A: Decentralized membership and failure detection. Nodes periodically exchange heartbeat information with random peers.

Q: How does HBase differ from Dynamo-style stores?
A: Range-partitioned regions, one RegionServer serving each region, strong single-row consistency, ZooKeeper for coordination, and support for range scans.

## Day 15: Queues and Streams
Q: Message queue vs log-based stream?
A: Queue (SQS, RabbitMQ): messages are deleted once acknowledged; workers compete for them. Log (Kafka): messages are retained; each consumer group tracks its own offset and can replay.

Q: How does Kafka keep messages in order?
A: Only within a partition. Give related events the same key (e.g. `account_id`) so they land in the same partition.

Q: The maximum parallelism of a Kafka consumer group?
A: The number of partitions. Extra consumers sit idle.

Q: At-most-once vs at-least-once delivery?
A: At-most-once: commit the offset, then process (can lose messages). At-least-once: process, then commit (can duplicate). At-least-once is the usual choice.

Q: How do you get exactly-once effects?
A: At-least-once delivery plus idempotent consumers: deduplicate by message ID with a unique constraint, or make the operation naturally idempotent.

Q: What's a dead-letter queue for?
A: It holds messages that failed after N retries, so a poison message doesn't block the queue. Alert on it and inspect manually.

Q: What's change data capture (CDC)?
A: Streaming database changes (e.g. Debezium → Kafka) to update caches, search indexes and data warehouses.

## Day 16: Reliability Patterns
Q: Rules for safe retries?
A: Retry only transient errors, use exponential backoff with jitter, cap the attempts, retry at one layer only, and only for idempotent operations.

Q: Why add jitter to retries?
A: Without it, clients retry in sync and hammer the recovering service (a thundering herd).

Q: The states of a circuit breaker?
A: Closed (normal; count failures) → Open (fail fast) → Half-open (allow trial requests) → back to Closed, or Open again.

Q: What's a bulkhead?
A: Separate resource pools per dependency, so one slow dependency can't use up the threads other features need.

Q: What's load shedding?
A: When overloaded, reject low-priority requests early (503) instead of slowing down for everyone.

Q: Liveness vs readiness checks?
A: Liveness: is the process alive? (Restart it if not.) Readiness: can it serve traffic yet? (Only route to it when ready.)

## Day 17: Rate Limiting and IDs
Q: How does a token bucket work?
A: The bucket holds up to `capacity` tokens and refills at `rate`. Each request takes a token; when the bucket is empty, requests are rejected. Allows controlled bursts.

Q: The flaw with fixed-window counters?
A: Bursts at window edges: a client can send up to 2× the limit across the boundary of two windows.

Q: The sliding window counter formula?
A: `current + previous × (1 − elapsed fraction of the current window)`. Close to exact, using only 2 counters.

Q: How do you make Redis rate limiting atomic across servers?
A: Run the check-and-update in a Lua script, or use `INCR` + `EXPIRE` for simple counters.

Q: The layout of a Snowflake ID?
A: 1 sign bit, a 41-bit millisecond timestamp, a 10-bit machine ID and a 12-bit sequence. 64 bits, time-sortable, no coordination per ID.

Q: Why are random UUIDv4 keys bad for B-tree indexes, and what's better?
A: Random inserts cause page splits and poor locality. Use time-ordered IDs: UUIDv7, ULID or Snowflake.

Q: Fail open vs fail closed for a rate limiter?
A: Fail open (allow requests) for most APIs, favoring availability. Fail closed for sensitive endpoints like login or payments.

## Day 18: Microservices
Q: When should you not split into microservices?
A: Small team, unclear domain boundaries, and no deploy contention or very different scaling needs. Start with a modular monolith.

Q: What's the strangler fig pattern?
A: Put a routing layer in front, build the new service alongside the old code, shift traffic over gradually, then remove the old path.

Q: Choreography vs orchestration for sagas?
A: Choreography: services react to each other's events. Decoupled, but the flow is hard to see. Orchestration: a central coordinator. Clear flow and error handling.

Q: What's a compensating action?
A: The undo step for one step of a saga, e.g. refund a payment when the inventory reservation fails.

Q: What's a distributed monolith?
A: Services that must deploy together, share databases or call each other in long synchronous chains. All the costs of microservices, none of the benefits.

Q: Sync or async between services: what's the guideline?
A: Queries ("get me X") → synchronous (REST/gRPC). State changes other services react to → events.

## Day 19: Consensus and Coordination
Q: What does a consensus algorithm need to make progress?
A: A majority (quorum) of nodes up and able to communicate.

Q: Raft leader election in one sentence?
A: A follower that stops hearing heartbeats becomes a candidate, increments the term, and wins with votes from a majority of nodes whose logs aren't newer than its own.

Q: When is a Raft log entry committed?
A: When the leader has replicated it to a majority of nodes.

Q: Why do consensus clusters use an odd number of nodes?
A: 4 nodes tolerate 1 failure, the same as 3; 5 tolerate 2. An even node adds cost, not fault tolerance.

Q: Why is a Redis lock with a TTL unsafe for correctness?
A: A paused client can keep writing after its lock expires and another client holds it. You need fencing tokens checked by the storage layer.

Q: How does HBase use ZooKeeper?
A: To elect the active HMaster, track live RegionServers through ephemeral nodes, and store the location of `hbase:meta`.

Q: Why not order events by wall-clock time across machines?
A: Clocks drift. Use logical clocks (Lamport, vector clocks) or a single sequencer.

## Day 20: Observability and Security
Q: The three pillars of observability?
A: Metrics (cheap; dashboards and alerts), logs (detailed events), traces (one request across services). Tie them together with a trace ID.

Q: The four golden signals?
A: Latency, traffic, errors, saturation.

Q: SLI vs SLO vs SLA?
A: SLI: what you measure. SLO: your internal target. SLA: a contract with customers and penalties, looser than the SLO.

Q: The monthly error budget for a 99.9% SLO?
A: About 43 minutes of downtime. Once it's used up, prioritize reliability over new features.

Q: Why alert on p99 latency instead of the average?
A: Averages hide slow outliers that hurt real users.

Q: What's envelope encryption?
A: Encrypt the data with a data key, then encrypt the data key with a master key held in a KMS. Master keys can be rotated without re-encrypting all the data.

Q: How do you secure webhooks?
A: HMAC-sign the payload; the receiver verifies the signature and timestamp (prevents replays). The sender retries with backoff; the receiver is idempotent.

## Day 21: Interview Framework
Q: The 6 steps of a design interview, with time budgets?
A: Requirements (5 min) → estimates (3) → API and data model (5) → high-level design (12) → deep dives (15) → wrap-up (5).

Q: What should you clarify in the requirements step?
A: 3–4 core features, scale, latency targets, consistency vs availability, read:write ratio, and durability.

Q: The most common design interview mistakes?
A: Skipping requirements, going deep too early, spending too long on estimates, overengineering, and ignoring failures and trade-offs.

Q: How should you phrase a trade-off?
A: "Option A gives X but costs Y. Given requirement Z, I'd choose A."

## Day 22: URL Shortener
Q: How many 7-character base62 codes are there?
A: 62⁷ ≈ 3.5 trillion.

Q: 301 or 302 for a URL shortener?
A: 301 is cached by browsers: less load, but you lose analytics on repeat clicks. 302 reaches you every time; choose it if analytics matter.

Q: How do you keep redirects fast while still collecting analytics?
A: Serve redirects from Redis or a CDN, and send click events to Kafka asynchronously for aggregation elsewhere.

## Day 23: Rate Limiter Design
Q: Where does a distributed rate limiter usually run?
A: As middleware in the API gateway, with counters in a Redis cluster and the rules cached in memory.

Q: How do you handle a hot key in a rate limiter?
A: Split the counter into subkeys, or give each gateway a local token budget that syncs to Redis periodically.

Q: What should a rate-limited response include?
A: `429 Too Many Requests` with `Retry-After`, plus `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`.

## Day 24: News Feed
Q: Fan-out on write vs fan-out on read?
A: Write (push): precompute each follower's feed. Fast reads, but costly for celebrities. Read (pull): merge posts at read time. Cheap writes, slow reads.

Q: The hybrid feed approach?
A: Push for normal users; pull celebrities' posts at read time; skip inactive users and rebuild their feed when they return.

Q: What's feed hydration?
A: The feed cache stores only post IDs; at read time, batch-fetch post bodies and author profiles from caches.

## Day 25: Chat System
Q: Why persist a chat message before acknowledging it?
A: So a message the sender saw as "sent" is never lost if the server crashes.

Q: How do chat servers route a message to the recipient?
A: A session service (Redis) maps each user's devices to chat servers. Forward the message through internal RPC or pub/sub; send a push notification if the user is offline.

Q: How do you avoid duplicate messages when the sender retries?
A: A client-generated message ID plus server-side deduplication (unique per conversation). The client also deduplicates when displaying.

Q: The best store for chat messages?
A: Wide-column (Cassandra or HBase): partition by `conversation_id`, cluster by a time-sortable `message_id`.

## Day 26: Notification System
Q: Why use separate queues per channel and priority?
A: An outage at one provider doesn't block other channels, and marketing bursts don't delay security alerts.

Q: How do you survive an SMS provider outage?
A: Retries with backoff, a circuit breaker, failover to a secondary provider, and a dead-letter queue after N failures.

Q: How do you avoid duplicate notifications?
A: An idempotency key at the API (unique constraint), workers recording each sent (notification, channel) pair, and idempotency keys sent to providers.

## Day 27: Payment System
Q: Why store money as integers?
A: Floats can't represent decimals like 0.1 exactly, so rounding errors build up. Use integer minor units (cents) or a decimal type.

Q: Double-entry ledger basics?
A: Every money movement is a set of entries that sum to zero (debits = credits). Entries are append-only; corrections are new reversing entries.

Q: The payment processor call times out. What do you do?
A: The outcome is unknown, so keep the payment `pending`. Query the processor by your payment ID or wait for its webhook; never guess. Any retry reuses the same idempotency key.

Q: What does reconciliation do?
A: Compares your ledger with the processor's settlement reports, usually daily, and flags any mismatches for investigation.

Q: How do you enforce the payment state machine?
A: Allow only valid transitions: `UPDATE ... WHERE id = ? AND status = 'pending'`. Webhook handlers are idempotent, because webhooks can arrive late, twice or out of order.

## Day 28: Mock Interview
Q: Your 3 interview stories, one line each?
A: Caching: more than 99% fewer queries per job. Consent store: owned the Apache HBase source of truth across clouds. Data Mask extraction: wrote the Python/Pydantic S3 backup layer.
