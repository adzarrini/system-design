# Day 19: Consensus and Coordination

**Week 3: Distributed systems patterns · ~75 min**

## Why it matters
Leader election, distributed locks and cluster configuration all depend on nodes **agreeing** despite failures. You don't need to implement Raft in an interview, but you should know what consensus provides, what uses it, and the traps with distributed locks. HBase relies on ZooKeeper, so you've already worked with it.

## Learn

### 1. The problem
- **Several nodes must agree on a value:**
  - Who's the leader?
  - Was this transaction committed?
  - What's the current configuration?
- **The difficulties:**
  - Messages get delayed or lost.
  - Nodes crash and restart.
  - Clocks drift.
  - Some nodes can be cut off from others (a network partition).
- **Consensus algorithms solve this:**
  - **Raft and Paxos:** general-purpose consensus algorithms.
  - **ZAB (ZooKeeper Atomic Broadcast):** ZooKeeper's version.
  - They work as long as a **majority (quorum)** of nodes is up and can communicate.

### 2. Raft at a high level
- **Roles:**
  - **Leader:** handles all requests.
  - **Followers:** replicate the leader's log.
  - **Candidates:** nodes trying to become leader.
- **Leader election:**
  1. A follower stops hearing heartbeats from the leader.
  2. It becomes a candidate, increments the **term** number, and asks for votes.
  3. A majority of votes makes it the leader for that term.
- **Log replication:**
  1. The leader appends each entry to its log.
  2. It sends the entry to followers.
  3. Once a **majority** have stored it, the entry is **committed**.
- **Safety rules:**
  - A node votes only for candidates whose log is at least as up to date as its own, so committed entries are never lost.
  - Terms act as fencing: a node that learns of a newer term steps down.
- **Cluster sizing:**
  - Use an odd number of nodes, usually 3 or 5.
  - 3 nodes tolerate 1 failure; 5 tolerate 2.
  - More nodes means slower writes, because more acknowledgments are needed.

### 3. Systems built on consensus
- **ZooKeeper:**
  - **Used by:** HBase, older Kafka, Hadoop.
  - **What it provides:**
    - A small, strongly consistent hierarchical store.
    - **Ephemeral nodes:** disappear when the client's session dies.
    - **Watches:** notify clients when data changes.
- **etcd:**
  - Raft-based.
  - Kubernetes' source of truth.
- **Consul:**
  - Service discovery and configuration storage.
- **Databases with built-in consensus:**
  - **Kafka KRaft (Kafka Raft):** Kafka's own Raft, which replaces ZooKeeper.
  - **CockroachDB and Spanner:** use consensus for every replica group.

**What they're used for:**
- **Leader election:**
  - Each candidate tries to create the same ephemeral node, and whoever succeeds is the leader.
  - If the leader dies, its session expires, the node disappears, and the others try again.
- **Service discovery and configuration**
- **Distributed locks**
- **Cluster membership:** who's alive.

**How HBase uses ZooKeeper:**
- The active HMaster is elected through it.
- RegionServers register themselves with ephemeral nodes; when one dies, its node disappears and the master reassigns its regions.
- It stores where the `hbase:meta` table lives.

### 4. Distributed locks: the traps
**Simple approach:** Redis `SET lock:job123 owner NX PX 30000` (set only if absent, expire after 30 seconds).

**The problem:**
1. Client A gets the lock.
2. A pauses for 40 seconds: a garbage-collection pause, or a network delay.
3. The lock expires, and client B gets it.
4. A wakes up and still believes it holds the lock.
5. Now **two clients** write at once.

**The fix: fencing tokens**
1. The lock service hands out an increasing number with each lock (33, then 34).
2. The storage system rejects any write carrying a token lower than one it has already seen.
3. So A's late write with token 33 is rejected after B wrote with 34.
- ZooKeeper's node version numbers can serve as fencing tokens.
- Redis alone doesn't provide them.

**Guidance:**
- **Locks for efficiency** (avoid doing the same work twice): Redis is fine, because an occasional double run is harmless.
- **Locks for correctness** (two writers would corrupt data): use a consensus-backed lock (ZooKeeper, etcd) with fencing, or redesign to avoid the lock. Database row locks and conditional writes often work.

### 5. Time and ordering
- **Physical clocks drift.** NTP (Network Time Protocol) keeps them only roughly in sync, so don't rely on timestamps to order events across machines.
- **Logical clocks:**
  - **Lamport timestamps:** a counter that increases with every event.
  - **Vector clocks:** can detect when two events happened concurrently (Day 14).
- **Google Spanner** uses TrueTime: atomic clocks and GPS (Global Positioning System) with a known error bound, plus waiting out that bound, to get global ordering.

## Interview angle
- **Don't build consensus yourself:** "For leader election I'd use etcd or ZooKeeper rather than building it."
- **When you use a lock, say what it's for:** efficiency or correctness. For correctness, mention fencing tokens.
- **Size quorums correctly:** a 5-node cluster tolerates 2 failures.

## Exercise
1. Explain Raft leader election in 60 seconds, out loud.
2. You run a nightly billing job on 3 servers for redundancy, and it must run exactly once. Design how only one server runs it, and what happens if that server dies mid-job. *(Hint: leader election through ZooKeeper or etcd, plus an idempotent job using a run ID [identifier] and checkpoints.)*
3. Draw the Redis lock + garbage-collection pause failure, then redraw it with fencing tokens.
4. Visualize Raft at thesecretlivesofdata.com/raft (10 minutes, very helpful).

## Check yourself
<details><summary>Why do consensus clusters use an odd number of nodes?</summary>
A majority of 4 is 3, the same as a majority of 5 is 3, but 4 nodes tolerate only 1 failure while 5 tolerate 2. An even node adds cost without adding fault tolerance.
</details>

<details><summary>Why is a Redis lock with a TTL (Time To Live) unsafe for correctness on its own?</summary>
A paused client can keep acting after its lock expired while another client holds it. Without fencing tokens checked by the storage layer, both can write.
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 8: "The Trouble with Distributed Systems" (the sections on clocks and process pauses)
- Martin Kleppmann: "How to do distributed locking" (blog post)
- The Raft paper, "In Search of an Understandable Consensus Algorithm" (sections 1–5)
