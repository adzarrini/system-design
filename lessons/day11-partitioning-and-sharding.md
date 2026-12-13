# Day 11: Partitioning and Sharding

**Week 2: Data and databases · ~75 min**

## Why it matters
Replication copies the same data; **partitioning (sharding)** splits data so each node holds only part of it. You shard when data or write traffic no longer fits on one machine. Choosing the shard key is one of the most important decisions in a design.

## Learn

### 1. Partitioning strategies
**Range partitioning**
- **How:** split by key ranges: A–F on node 1, G–M on node 2, and so on.
- **Pros:** range scans are efficient (all of "user 1000–2000" sits together).
- **Cons:** hot spots when keys are sequential (timestamps all land on the last range).
- **Used by:** HBase regions, Bigtable, and range-sharded SQL (Structured Query Language).

**Hash partitioning**
- **How:** `partition = hash(key) mod N`, or a range of hash values per node.
- **Pros:** spreads load evenly.
- **Cons:** range scans need to query every partition.
- **Used by:** Cassandra, DynamoDB, most sharded caches.

**Compound keys (both at once)**
- **How:** hash the first part of the key to choose the partition, and sort by the second part within the partition.
- **Example:** Cassandra's `PRIMARY KEY ((user_id), created_at)`. All of a user's posts live on one partition, sorted by time.

### 2. The problem with `hash mod N`
- **The problem:** going from N=4 to N=5 nodes moves about 80% of the keys. That's a huge migration, and an empty cache if the nodes are cache servers.
- **Consistent hashing fixes this:**
  - Place nodes on a hash ring, and store each key on the next node clockwise.
  - Adding or removing a node moves only about 1/N of the keys.
- **Virtual nodes:**
  - Each physical node appears at many points on the ring.
  - This evens out the load and lets stronger machines take more of the ring.
- **Used by:** Cassandra, DynamoDB, Memcached clients, and load balancers that route by key.

```
Hash ring (0 → 2^32, wrapping around):

    0 ──── A(10) ──── k1(25) ──── B(40) ──── k2(55) ──── C(70) ──── k3(90) ──→ wraps to 0

k1 → B   (next node clockwise from 25 is B at 40)
k2 → C
k3 → A   (wraps past the end to A at 10)

Add node D at 50:  only k2 moves (from C to D). k1 and k3 stay put.
```
Draw this as a circle yourself. It's a common whiteboard question.

### 3. Rebalancing
- **Fixed number of partitions:** create many more partitions than nodes (for example 1,000 partitions on 10 nodes) and move whole partitions as nodes join.
  - **Used by:** Elasticsearch, Riak.
- **Dynamic splitting:** split a partition when it grows too big.
  - **Used by:** HBase region splits, Bigtable.
- **Plan migrations to be gradual.** Moving data uses network bandwidth and can hurt latency.

### 4. Choosing a shard key
- **A good shard key:**
  - Has **high cardinality** (many different values).
  - **Spreads load evenly**, for both data size and traffic.
  - **Matches the main query**, so most queries hit one shard.
- **Common choices:**
  - `user_id`, for user-centric apps
  - `tenant_id`, for B2B (Business-to-Business) SaaS (Software as a Service). Salesforce shards by org.
  - `conversation_id`, for chat
- **Bad choices:**
  - `country` (low cardinality, uneven)
  - `created_at` (everything new goes to one shard)
  - `status` (few values)

### 5. What sharding makes harder
- **Cross-shard queries:**
  - **Scatter-gather:** send the query to every shard and merge the results. Slow, and limited by the slowest shard.
- **Cross-shard transactions:**
  - Need two-phase commit or sagas (Days 12 and 18), so avoid them by choosing the key well.
- **Secondary indexes:**
  - **Local (per-shard):** writes are cheap, but reads must ask every shard.
  - **Global:** reads go to one place, but writes are slower and the index is often updated asynchronously.
- **Hot keys:**
  - One huge tenant or celebrity can overload its shard.
  - **Fix:** split that key further, for example by adding a random suffix to spread its writes.

### 6. Partitioning plus replication
- **Each partition is replicated**, usually 3 copies.
- **One physical node** holds a leader for some partitions and followers for others.

## Interview angle
- **When data outgrows one node, say:** "I'd shard by X because most queries are per-X. That keeps them on one shard."
- **Then name the hot-key risk and your mitigation.**
- **Bring up consistent hashing** when designing caches or key-value stores.

## Exercise
1. Choose a shard key, and give the main risk, for each:
   - (a) a multi-tenant SaaS CRM (Customer Relationship Management)
   - (b) chat messages
   - (c) an e-commerce orders table where users view their own orders and merchants view theirs
   - (d) a metrics system storing CPU (Central Processing Unit) samples every 10 s from 1M servers
2. Implement consistent hashing in Python with virtual nodes. Use `bisect` on a sorted list of hashes. Add a node and count how many keys move.

<details><summary>Suggested answers for 1</summary>

- (a) `tenant_id`. Risk: one giant tenant. Mitigation: dedicated shards for large tenants.
- (b) `conversation_id`, sorted by time within it. Risk: huge group chats.
- (c) `user_id` for the user view, with a separate copy indexed by merchant (written via an event or a global secondary index). There's a conflict between two access patterns.
- (d) A hash of `(server_id, time bucket)`. Avoid pure time-based keys, which create a hot spot.
</details>

## Check yourself
<details><summary>How many keys move when you add a node with consistent hashing vs mod N?</summary>
Consistent hashing: about 1/(N+1) of the keys, only those the new node takes over. Mod N: almost all keys change partitions.
</details>

<details><summary>Why are sequential row keys bad in HBase, and how do you fix them?</summary>
New writes all land in the last region, one RegionServer, which becomes a hot spot. Fix it by salting (prefixing a hash bucket), hashing the key, or reversing it (for example a reversed timestamp).
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 6: "Partitioning"
- Alex Xu Vol. 1, Ch. 5: "Design consistent hashing"
