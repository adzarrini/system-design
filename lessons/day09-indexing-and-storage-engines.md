# Day 9: Indexing and Storage Engines

**Week 2: Data and databases · ~75 min**

## Why it matters
Knowing how a database stores data on disk explains why some databases are good at writes (Cassandra, HBase) and others at reads (Postgres). It also explains why a missing index can take a system down.

## Learn

### 1. What an index is
- **What it does:** an index is an extra data structure that finds rows without scanning the whole table.
- **Trade-off:** faster reads, but slower writes, because every insert or update must also update each index. Indexes also use storage.
- **Rule:** index the columns you filter, join or sort on. Don't index everything.

### 2. B-trees: the default in relational databases
- **Structure:** a balanced tree of fixed-size pages (~4–16 KB [kilobytes]), kept sorted by key.
- **Lookup:** O(log n) page reads. A few levels cover billions of rows, and the top levels stay in memory.
- **Writes:** update the page in place. A write-ahead log (WAL) makes writes crash-safe.
- **Strengths:** fast reads and range queries, and predictable performance.
- **Weakness:** random writes to many different pages are slower than appending.
- **Used by:** Postgres, MySQL InnoDB, most relational databases.

### 3. LSM trees: built for heavy writes
**Used by:** HBase, Cassandra, RocksDB, LevelDB

**How writes work:**
1. **Write-ahead log:** append the write to a log for durability.
2. **Memtable:** insert it into an in-memory sorted structure. *(In HBase this is called the MemStore.)*
3. **Flush:** when the memtable fills, write it to disk as an immutable sorted file, called an **SSTable (Sorted String Table)**. *(In HBase: an HFile.)*
4. **Compaction:** in the background, merge SSTables, drop overwritten values, and remove deleted entries (marked by "tombstones").

**How reads work:**
1. Check the memtable first.
2. Then check SSTables from newest to oldest.
3. **Bloom filters** skip files that definitely don't contain the key.

**Trade-offs:**
- **Strengths:** very fast writes (sequential appends) and good compression.
- **Weaknesses:**
  - Reads may check several files.
  - Compaction uses CPU (Central Processing Unit) and disk in the background.
  - **Write amplification:** the same data is rewritten several times during compactions.

### 4. B-tree vs LSM
| | B-tree | LSM (Log-Structured Merge) tree |
|---|---|---|
| Writes | Slower (random page updates) | Faster (sequential appends) |
| Reads | Faster, predictable | Slower; Bloom filters help |
| Space | Some fragmentation | Better compression |
| Background work | Little | Compaction |
| Choose for | Read-heavy workloads, OLTP (Online Transaction Processing) | Write-heavy workloads, time series, logs |

### 5. Kinds of indexes
- **Primary / clustered index:**
  - The table rows are stored in this key's order.
  - In InnoDB the primary key is clustered.
- **Secondary index:**
  - A separate structure that points back to the row.
- **Composite index:**
  - An index on `(a, b)` helps queries on `a`, and on `a AND b`.
  - It doesn't help queries on `b` alone ("leftmost prefix" rule).
- **Covering index:**
  - The index holds every column the query needs, so the database never reads the table.
- **Hash index:**
  - O(1) exact lookups, but no range queries.
- **Inverted index:**
  - Maps each word to the documents containing it. This is how full-text search works (Elasticsearch).
- **Geospatial indexes:**
  - Geohash, quadtrees, R-trees. Used for "find nearby" queries.

### 6. Reading a query plan
- **Command:** `EXPLAIN ANALYZE` in Postgres.
- **What to look for:**
  - **Seq Scan** on a large table where an **Index Scan** was expected.
  - Row-count estimates that are far from the actual counts.
- **N+1 queries:**
  - What it is: one query, then one more query per result row.
  - Why it's bad: it's slow because of round trips, not because of disk.
  - *This is what your caching layer fixed.*

## Interview angle
- **When a design has a hot read path, say which index supports it.** For example: "index on `(user_id, created_at DESC)` for the user's timeline query."
- **When asked about a write-heavy system, mention LSM-based stores and why they suit it.**

## Exercise
1. Table `orders(id, user_id, status, created_at, total)`. Which index supports each query?
   - `WHERE user_id = ? ORDER BY created_at DESC LIMIT 20`
   - `WHERE status = 'pending' AND created_at < ?`
   - `SELECT SUM(total) WHERE user_id = ?`
2. Explain to an imaginary interviewer, in 2 minutes, why HBase writes are fast.
3. If you have Postgres locally: create a table with 1M rows, run `EXPLAIN ANALYZE` on a filtered query, add an index, and compare.

<details><summary>Suggested answers for 1</summary>

- A composite index on `(user_id, created_at DESC)`.
- A composite index on `(status, created_at)`, or a partial index `WHERE status = 'pending'`.
- An index on `(user_id)` that includes `total`, making it a covering index: `CREATE INDEX ... ON orders(user_id) INCLUDE (total)`.
</details>

## Check yourself
<details><summary>What does a Bloom filter tell you, and what can't it tell you?</summary>
It can say "definitely not present" or "maybe present". It never gives false negatives but can give false positives. LSM stores use it to skip SSTables that can't contain the key.
</details>

<details><summary>Why does an index on (a, b) not help a query filtering only on b?</summary>
The index is sorted by a first, then by b within each a. Values of b are scattered across the whole index, so there's no contiguous range to read.
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 3: "Storage and Retrieval" (the most important chapter this week)
- "Use The Index, Luke" (use-the-index-luke.com), free, about SQL (Structured Query Language) indexing
