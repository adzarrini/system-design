# Day 14: Week 2 Review and Design: Distributed Key-Value Store

**Week 2: Data and databases · ~2 hours (weekend)**

## Why it matters
"Design a key-value store" (like DynamoDB or Cassandra) uses every concept from this week at once: partitioning, replication, consistency, storage engines and failure handling. It's a well-known interview question, especially for infrastructure roles.

## Part 1: Quick review (20 min)
Answer out loud without notes:
1. When would you pick a wide-column store over Postgres? (Day 8)
2. B-tree vs LSM (Log-Structured Merge) tree: which is better for writes, and why? (Day 9)
3. What does W + R > N guarantee? (Day 10)
4. Why is consistent hashing better than `hash mod N`? (Day 11)
5. What's write skew? What does PACELC (Partition: Availability or Consistency; Else: Latency or Consistency) add to CAP (Consistency, Availability, Partition tolerance)? (Day 12)
6. Tell your consent store story in under 3 minutes. (Day 13)

## Part 2: Design a distributed key-value store (75 min)
Spend 40 minutes on your own design before reading the reference.

### Requirements
- **API (Application Programming Interface):** `put(key, value)` and `get(key)`. Values are under 10 KB (kilobytes).
- **Non-functional:**
  - Billions of keys, petabyte scale.
  - High availability: still accepts writes when some nodes fail.
  - Low latency.
  - Consistency level adjustable per request.
  - Automatic scaling.

### Work through these steps
1. How do you spread keys across nodes?
2. How do you replicate them? How many copies, and where?
3. How do reads and writes work? How do you trade consistency against latency?
4. How do nodes find each other and detect failures?
5. How do you handle a node that's temporarily down? Permanently gone?
6. How does a single node store data on disk?
7. How do you resolve conflicting writes?

### Reference design (read after your attempt)
<details><summary>Show reference</summary>

**Partitioning: consistent hashing with virtual nodes** (Day 11)
- Keys spread evenly across nodes.
- Adding a node moves only about 1/N of the keys.
- More powerful machines get more virtual nodes.

**Replication: N = 3**
- A key is stored on the next 3 distinct physical nodes clockwise on the ring (its "preference list").
- Put those replicas in different racks or availability zones.

**Reads and writes: quorum** (Day 10)
- Any node can act as **coordinator** for a request.
- The coordinator sends the request to all N replicas:
  - A write succeeds after **W** acknowledgments.
  - A read returns after **R** responses.
- Tunable per request:
  - W=1, R=1 → fast but eventual.
  - W=2, R=2 → reads always see the latest successful write (2 + 2 > 3).

**Conflict resolution**
- **Simple: last-write-wins** using timestamps. Accepts that some concurrent writes are lost. Cassandra does this.
- **Better: vector clocks.** These detect truly concurrent versions and return both to the client to merge. The original Dynamo paper used this approach for shopping carts.

**Membership and failure detection**
- **Gossip protocol:** each node periodically exchanges a list of the nodes it has heard from with random peers. A node is suspected dead if it hasn't been heard from within a timeout.
- **No single master,** so there's no single point of failure.

**Temporary failures**
- **Sloppy quorum + hinted handoff:** if a replica is down, another node accepts the write with a "hint" and delivers it when the replica returns.
- **Effect:** writes stay available.

**Permanent failures**
- **Anti-entropy** with **Merkle trees:** replicas compare hashes of key ranges to find differences quickly and sync only what differs.

**Storage engine on each node: LSM tree** (Day 9)
- Write-ahead log → memtable → SSTables (Sorted String Tables) + compaction.
- Bloom filters to skip SSTables that can't hold the key.

**Diagram**
```
Client → any node (coordinator)
           │  hash(key) → ring position → preference list [B, C, D]
           ├──► B  (WAL → memtable → SSTables)
           ├──► C
           └──► D        success after W acks
Gossip between all nodes; Merkle-tree anti-entropy in background
```

**Trade-offs to state**
- **AP (Available and Partition-tolerant) by default,** with consistency tunable per request.
- **Last-write-wins** is simple but loses concurrent updates.
- **No range scans:** hashing breaks key order. If range scans are needed, use range partitioning, as HBase does.
</details>

## Part 3: Compare with HBase (15 min)
HBase solves a similar problem differently. Fill in this table from what you know:

| | Dynamo-style (above) | HBase |
|---|---|---|
| Partitioning | Consistent hashing | ? |
| Leader per key? | No (leaderless) | ? |
| Consistency | Tunable, eventual by default | ? |
| Coordination | Gossip | ? |
| Range scans | No | ? |

<details><summary>Answers</summary>

Range partitioning by row key (regions) · Yes, one RegionServer serves each region · Strong for single-row operations · ZooKeeper + HMaster · Yes, efficient scans over row key ranges.
</details>

## Check yourself
<details><summary>What does hinted handoff give you, and what's the risk?</summary>
Writes stay available when a replica is down. The risk: until the hint is delivered, a quorum read might miss the latest write, so consistency is weaker during failures.
</details>

<details><summary>Why use Merkle trees for anti-entropy?</summary>
Comparing hashes of ranges lets two replicas find exactly which keys differ by exchanging little data. They don't have to compare every key.
</details>

## Read more
- Alex Xu Vol. 1, Ch. 6: "Design a key-value store"
- The Amazon Dynamo paper (2007), sections 4.1–4.8; readable and famous
