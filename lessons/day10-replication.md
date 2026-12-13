# Day 10: Replication

**Week 2: Data and databases · ~75 min**

## Why it matters
Replication keeps copies of data on several machines. It gives you **availability** (survive a node failure), **read scaling** (spread reads across copies) and **lower latency** (a copy near the user). Every design question about "what if this database dies?" is answered with replication.

## Learn

### 1. Single-leader (primary-replica) replication
- **How it works:**
  - All writes go to the **leader**.
  - The leader streams changes (its write-ahead log, or a log of changed rows) to **followers**.
  - Reads can go to followers.
- **Used by:** Postgres, MySQL, MongoDB, and HBase (each region has one serving RegionServer).
- **Pros:** simple, and no write conflicts.
- **Cons:** the leader is a write bottleneck, and failing over to a new leader is tricky.

### 2. Synchronous vs asynchronous replication
| | Synchronous | Asynchronous |
|---|---|---|
| Write confirmed when | Follower(s) have the data | Leader has the data |
| Durability | No data loss on leader failure | Recent writes can be lost |
| Latency | Higher (waits for a follower) | Lower |
| Availability | A slow follower blocks writes | Followers can lag freely |

**Common compromise ("semi-synchronous"):**
- One follower is synchronous.
- The rest are asynchronous.

### 3. Replication lag and the problems it causes
With asynchronous followers, reads can return stale data:
- **Read-your-writes:** a user updates their profile, refreshes, and sees the old version.
  - **Fix:** read a user's own data from the leader for a short time after they write, or track the write position and read from a follower that has caught up.
- **Monotonic reads:** a user sees new data, then old data, because two reads hit different followers.
  - **Fix:** pin each user to one follower.
- **Consistent prefix:** a reader sees an answer before the question that caused it.
  - **Fix:** keep causally related writes in the same partition.

### 4. Failover
1. **Detect** that the leader is dead, usually through missed heartbeats and timeouts.
2. **Choose** a new leader: usually the most up-to-date follower, through consensus (Day 19).
3. **Reconfigure** clients and the remaining followers to use the new leader.

**Dangers:**
- **Lost writes:** asynchronous writes the old leader never sent are gone.
- **Split brain:** two nodes both believe they're the leader and both accept writes.
  - **Fix:** **fencing** — give each leader a number that increases, so storage rejects writes from a leader with an old number.
- **Timeout tuning:**
  - Too short → unnecessary failovers.
  - Too long → longer downtime.

### 5. Multi-leader replication
- **How it works:** several leaders accept writes, often one per data center, and sync with each other.
- **Pros:**
  - Local writes in each region.
  - Each data center keeps working if another fails.
- **Cons:** **write conflicts**, when the same record is edited in two places at once.
- **Conflict resolution options:**
  - **Last-write-wins (LWW)**, based on timestamps. Simple, but it silently drops data.
  - **Merge functions**, or CRDTs (Conflict-free Replicated Data Types, data types designed to merge automatically).
  - **Ask the application or the user** to resolve it.

### 6. Leaderless replication (Dynamo-style)
**Used by:** Cassandra, DynamoDB, Riak

- **How it works:** the client writes to several replicas directly, and reads from several.
- **Quorums:** with N replicas, write to W and read from R. If **W + R > N**, every read overlaps at least one up-to-date replica.
  - **Example:** N=3, W=2, R=2.
- **Repairing stale replicas:**
  - **Read repair:** fix stale replicas during reads.
  - **Anti-entropy:** a background process that compares replicas (using Merkle trees) and fixes differences.
  - **Hinted handoff:** another node holds writes for a replica that's down, then delivers them when it returns.
- **Tunable:** choose W and R per query to trade consistency against latency.

## Your story
The Global Consent Store was the source of truth across multiple clouds. Be ready to answer:
- How was data replicated between environments: synchronous or asynchronous?
- What happened if one environment was unreachable?
- How did you avoid conflicting writes to the same consent record?
- What was the impact of replication lag? For example, could someone revoke consent and still be processed in another environment for a few seconds?

If you don't remember the details, describe how you *would* reason about them. That's what interviewers are testing.

## Exercise
1. Draw a primary with two replicas. Walk through what happens when the primary dies with 2 seconds of unreplicated writes.
2. N=5 replicas. Which (W, R) pairs give strong reads? Which pair is fastest for writes while keeping strong reads?
3. A social app shows "your post was published", but the user's profile page doesn't show it. Name the problem and two fixes.

<details><summary>Answers</summary>

1. A follower is promoted. The 2 seconds of writes are lost unless replication was synchronous. If the old primary comes back, it must not accept writes (fencing), and its unreplicated writes are discarded or reconciled.
2. Any pair with W + R > 5: (1,5), (2,4), (3,3), (4,2), (5,1). The fastest writes with strong reads: W=1, R=5. But then one failed replica blocks every read; (3,3) is the balanced choice.
3. A read-your-writes violation from replication lag. Fixes: read the user's own profile from the leader for N seconds after they write, or wait until a follower has caught up to the user's last write.
</details>

## Check yourself
<details><summary>What is split brain and how do you prevent it?</summary>
Two nodes both act as leader and accept conflicting writes. Prevent it with consensus-based leader election and fencing tokens, so the old leader's writes are rejected.
</details>

<details><summary>Why would you accept asynchronous replication despite possible data loss?</summary>
Lower write latency, and the leader keeps working when followers are slow or down. Many systems accept losing a tiny window of writes, or add one synchronous follower for durability.
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 5: "Replication"
