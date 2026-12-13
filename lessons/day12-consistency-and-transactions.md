# Day 12: Consistency, Transactions and CAP

**Week 2: Data and databases · ~75 min**

## Why it matters
"Strong or eventual consistency?" is a question in nearly every design. For fintech companies like Plaid, transactions and isolation are central: money must never be double-spent or lost.

## Learn

### 1. ACID
- **Atomicity:** all of a transaction happens, or none of it does. If something fails midway, it rolls back.
- **Consistency:** the data moves from one valid state to another (constraints hold). This is mostly your application's job.
- **Isolation:** concurrent transactions don't interfere. How much they can interfere depends on the isolation level.
- **Durability:** once committed, data survives crashes (the write-ahead log and replication guarantee this).

### 2. Isolation levels and the anomalies they prevent
| Level | Prevents | Still allows |
|---|---|---|
| Read uncommitted | Almost nothing | Dirty reads (seeing data from an uncommitted transaction) |
| **Read committed** (Postgres default) | Dirty reads, dirty writes | Non-repeatable reads, lost updates, write skew |
| **Repeatable read / snapshot isolation** | Above, plus non-repeatable reads | Write skew |
| **Serializable** | Everything; it acts as if transactions ran one at a time | Nothing, but it's slower and transactions may abort and need retrying |

**Anomalies to know by name:**
- **Lost update:**
  - Two transactions read balance=100, both add 10, and both write 110. One update is lost.
  - **Fixes:**
    - An atomic update: `UPDATE ... SET balance = balance + 10`.
    - `SELECT ... FOR UPDATE`, which locks the row.
    - Optimistic locking with a version column.
- **Write skew:**
  - Two doctors both check "at least one other doctor is on call", then both go off call.
  - Each transaction was valid on its own; together they break the rule.
  - **Fix:** serializable isolation, or explicitly lock the rows you checked.

### 3. Optimistic vs pessimistic concurrency
- **Pessimistic:**
  - **How:** lock first (`SELECT ... FOR UPDATE`).
  - **Best when:** contention is high.
  - **Risks:** deadlocks; reduces concurrency.
- **Optimistic:**
  - **How:**
    1. Read the row along with its `version`.
    2. Write with `UPDATE ... WHERE id=? AND version=?`.
    3. If 0 rows were updated, someone else changed it first, so retry.
  - **Best when:** conflicts are rare.

### 4. Distributed transactions
- **Two-phase commit (2PC):**
  - **How:**
    1. A coordinator asks every participant to "prepare".
    2. If all agree, it tells them all to "commit".
  - **Guarantee:** atomic across databases.
  - **Weakness:** blocking. If the coordinator dies after prepare, participants hold their locks until it recovers.
  - **Use:** rarely, in high-scale systems.
- **Sagas** (Day 18): a sequence of local transactions, each with a **compensating action** that undoes it on failure. Eventually consistent, and the usual choice in microservices.
- **Transactional outbox:** write your data change and an "event to publish" row in the same local transaction; a separate process publishes the event. This avoids the dual-write problem (the database write succeeds but the event publish fails).

### 5. Consistency models (from strongest to weakest)
- **Linearizable (strong):**
  - The system behaves as if there's one copy of the data.
  - Once a write completes, every later read sees it.
- **Causal:**
  - Cause comes before effect: replies appear after their questions.
  - Unrelated writes may appear in any order.
- **Read-your-writes, monotonic reads:**
  - Guarantees for a single user's session (Day 10).
- **Eventual:**
  - If writes stop, all replicas eventually agree.
  - There's no bound on how stale reads can be in the meantime.

### 6. CAP and PACELC
**CAP (Consistency, Availability, Partition tolerance):** when a **network partition** happens, a distributed system must choose:
- **Consistency (CP: Consistent and Partition-tolerant):**
  - **Behavior:** refuse some requests rather than return stale or conflicting data.
  - **Examples:** HBase, ZooKeeper, Google Spanner, bank ledgers.
- **Availability (AP: Available and Partition-tolerant):**
  - **Behavior:** answer every request, possibly with stale data, and reconcile later.
  - **Examples:** Cassandra and DynamoDB in their default settings, DNS (Domain Name System), shopping carts.

Partitions aren't optional on a real network, so the real choice is **C or A during a partition**.

**PACELC (Partition: Availability or Consistency; Else: Latency or Consistency)** extends this:
- **If there's a Partition:** choose **A** or **C**.
- **Else (normal operation):** choose **L**atency or **C**onsistency.
- **Why it's more useful:** even without failures, stronger consistency costs latency (waiting on replicas and quorums).

### 7. Choosing per feature
Different data in the same system needs different guarantees:
- **Balances, payments, inventory counts, consent status:** strong consistency.
- **Like counts, view counts, feeds, recommendations:** eventual consistency is fine.

## Interview angle
- **Choose consistency per feature, and say why.** For example: "Account balance: strongly consistent, single-leader Postgres, serializable or row locks. Transaction history feed: eventually consistent read replicas are fine."
- **Use the anomaly names** ("this would cause a lost update, so…"). It's a strong signal.

## Exercise
1. Write pseudocode for a money transfer between two accounts that is safe under concurrency. Show both the pessimistic and the optimistic version. How do you avoid deadlock when two transfers go in opposite directions? *(Hint: lock accounts in a consistent order, such as by ID [identifier].)*
2. Classify as CP or AP, with a sentence each: a bank ledger, a DNS system, a social media like counter, a consent store, a distributed lock service.
3. Explain the transactional outbox pattern in your own words and draw it.

## Check yourself
<details><summary>What's the difference between a lost update and write skew?</summary>
A lost update: two transactions modify the same row and one overwrites the other. Write skew: two transactions read overlapping data and each modify a different row, together breaking a rule that each checked on its own.
</details>

<details><summary>Why is 2PC rarely used in high-scale microservices?</summary>
It's blocking and slow. Participants hold locks while waiting for the coordinator, and a coordinator failure can stall everyone. Sagas plus idempotency are usually preferred.
</details>

<details><summary>Should a consent store be CP or AP? Why?</summary>
Generally CP for the consent decision. Processing someone's data after they revoked consent is a compliance violation, so refusing or delaying is safer than acting on a stale "granted".
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 7: "Transactions", and Ch. 9: "Consistency and Consensus" (first half)
- Martin Kleppmann, "Please stop calling databases CP or AP" (blog post)
