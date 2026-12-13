# Day 8: SQL vs NoSQL

**Week 2: Data and databases · ~75 min**

## Why it matters
"Which database would you use?" comes up in every design. A good answer names a specific type, says why it fits the access pattern, and says what you give up.

## Learn

### 1. Relational (SQL) databases
**Examples:** PostgreSQL, MySQL, Oracle
- **Data model:** tables with a fixed schema, related by foreign keys, queried with SQL (Structured Query Language), including joins and aggregates.
- **Strengths:**
  - ACID (Atomicity, Consistency, Isolation, Durability) transactions.
  - Flexible queries you don't have to plan in advance.
  - Integrity through constraints.
  - Decades of mature tooling.
- **Weaknesses:**
  - Scaling writes past one node needs sharding (Day 11), and joins across shards are hard.
  - Schema changes on huge tables can be slow.
- **Use when:** data is relational, you need transactions (money, orders, inventory), or query patterns aren't known yet.

### 2. NoSQL families
| Type | Model | Examples | Good for |
|---|---|---|---|
| **Key-value** | `key → blob` | Redis, DynamoDB, Memcached | Caches, sessions, simple fast lookups |
| **Document** | `key → JSON document` | MongoDB, DynamoDB, Couchbase | Flexible or nested data per entity (profiles, catalogs) |
| **Wide-column** | Row key → column families → many columns, sorted by key | **HBase**, Cassandra, Bigtable | Huge write volumes, time series, sparse data, very large scale |
| **Graph** | Nodes and edges | Neo4j, Neptune | Relationships: social graphs, fraud rings, recommendations |
| **Search** | Inverted index | Elasticsearch, OpenSearch | Full-text search, log analytics |
| **Time series** | Time-ordered points | InfluxDB, TimescaleDB, Prometheus | Metrics, IoT (Internet of Things), financial ticks |

### 3. Wide-column stores in depth (your area)
**HBase:**
- **Data model:** data is sorted by **row key** and split into **regions**, which are served by RegionServers.
- **Storage:** sits on HDFS (Hadoop Distributed File System) and uses ZooKeeper for coordination.
- **Consistency:** strongly consistent for single-row reads and writes.
- **Row key design is everything:**
  - **Scans** over a key range are fast.
  - **Sequential keys** (timestamps, increasing IDs [identifiers]) send all writes to one region. Prevent this by **salting** or **hashing** the key prefix.

**Cassandra:**
- **Architecture:** leaderless, with **tunable consistency** (choose how many replicas must answer each read or write).
- **Tradeoffs:** very high write throughput and multi-datacenter support, with eventual consistency by default.

**Design approach:** you design the schema **around your queries**. Duplicating data across tables is normal.

### 4. How to choose
Ask these questions in order:
1. **Do I need multi-row transactions or complex joins?** → SQL.
2. **What's the access pattern?** Lookups by a single key → key-value or document. Range scans over sorted keys → wide-column. Relationships → graph. Text search → search engine.
3. **What scale?** If it fits on one big Postgres node with read replicas, start there. Most systems never outgrow it.
4. **How consistent must it be?** (Day 12)

**Polyglot persistence:** real systems combine several stores. For example: Postgres for orders, Redis for sessions, S3 (Simple Storage Service) for images, Elasticsearch for search, Kafka for events.

### 5. Common myths
- **"NoSQL (Not Only SQL) scales, SQL doesn't."** Postgres with replicas and sharding (Citus, Vitess for MySQL) scales very far. NoSQL makes scaling easier by giving up joins and transactions.
- **"NoSQL means no schema."** The schema still exists; your application enforces it when it reads the data.

## Interview angle
- **Name a specific database and a reason.** For example: "Postgres for payments because we need transactions," or "Cassandra for chat messages because they're append-heavy and partitioned by conversation."
- **Use your experience:** "At Salesforce I designed an HBase-backed consent store, so I'm comfortable designing row keys for wide-column stores."

## Exercise
Pick a database for each and give a one-line reason:
1. Bank account balances and transfers
2. User sessions for a web app
3. Chat messages for a messaging app with 1B messages a day
4. Product catalog where each category has different attributes
5. "People you may know" recommendations
6. Searching log lines for an error message
7. Storing consent records (user, purpose, granted/revoked, timestamp) across clouds

<details><summary>Suggested answers</summary>

1. Relational (Postgres): ACID transactions and constraints.
2. Redis: fast key-value storage with TTLs (Time To Live values).
3. Cassandra or HBase: high write volume, partitioned by conversation, time-ordered.
4. Document store (MongoDB/DynamoDB), or Postgres with JSONB (JSON Binary).
5. Graph database, or precomputed results in a key-value store.
6. Elasticsearch/OpenSearch: inverted index for full-text search.
7. A wide-column store like HBase (your design), with the row key built from user and purpose. Or relational if volume allows. Strong consistency matters for compliance.
</details>

## Check yourself
<details><summary>What's the biggest risk in HBase row key design?</summary>
Hot spotting. Monotonically increasing keys send all writes to one region. Fix it with salting, hashing or reversing the key prefix.
</details>

<details><summary>When would you pick Postgres even at a large company?</summary>
When you need transactions, joins or flexible queries and the data fits on one primary (with replicas), or can be sharded by an obvious key like tenant ID.
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 2: "Data Models and Query Languages"
- System Design Primer: "Database" → "NoSQL"
