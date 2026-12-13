# Day 24: Design a News Feed

**Week 4: Interview practice · ~90 min**

Take **40 minutes** to design it yourself before reading the reference.

## The problem
Design the home feed of a Twitter- or Instagram-like app. Users post, follow other users, and see a feed of recent posts from people they follow. Assume 300M DAU (Daily Active Users).

---

## Reference design
<details><summary>Show reference (after your attempt)</summary>

### 1. Requirements
- **Functional:** create a post, follow and unfollow, view the home feed (newest first, paginated).
- **Non-functional:**
  - Loading the feed is fast: under 200 ms (milliseconds) at p99 (99th percentile).
  - New posts appear within a few seconds (eventual consistency is fine).
  - Highly available.
  - Very read-heavy.

### 2. Estimates
- **Posts:** 300M DAU × 1 post/day ≈ **3,500 writes/sec**.
- **Feed loads:** 300M × 10/day ≈ **35,000 reads/sec** (peak ~100K).
- **Follows:** about 200 on average, with heavy skew (celebrities have tens of millions of followers).

### 3. API
```
POST /v1/posts                 {text, media_ids[]} → 201
POST /v1/users/{id}/follow
GET  /v1/feed?cursor=&limit=20 → {posts[], next_cursor}
```

### 4. Data model
- `posts(post_id, author_id, text, media_urls, created_at)`
  - Sharded by `author_id` or `post_id`.
  - Stored in Cassandra or a sharded SQL (Structured Query Language) database.
  - Use time-sortable IDs (identifiers, Snowflake).
- `follows(follower_id, followee_id)`
  - Needs lookups in both directions: "who do I follow" and "who follows me".
  - Store it twice, once indexed each way.
- `feed_cache:{user_id}`
  - A Redis list or sorted set of recent post IDs (for example the last 500).
- **Media:** in S3 (Simple Storage Service) + CDN (Content Delivery Network, Day 4).

### 5. The core decision: fan-out on write vs fan-out on read
**Fan-out on write (push)**
- **How it works:**
  - When a user posts, a worker adds the post ID to every follower's feed cache.
  - Reading the feed is then a single Redis read.
- **Pros:** very fast reads.
- **Cons:**
  - Expensive writes for celebrities: one post with 50M followers means 50M writes.
  - Wasted work for inactive followers.

**Fan-out on read (pull)**
- **How it works:**
  - When a user opens their feed, fetch recent posts from everyone they follow and merge them.
- **Pros:** cheap writes, always fresh.
- **Cons:** slow, expensive reads (200 lookups plus a merge for every feed load).

**Hybrid (what real systems do)**
- **Normal users:** push to their followers' feed caches.
- **Celebrities** (followers above a threshold, for example 100K): don't fan out. At read time, merge their recent posts into the follower's cached feed.
- **Inactive users:** skip the push for them; rebuild their feed on demand when they return.

### 6. High-level design
```
Write path:
Client → LB → Post service → posts DB
                          → Kafka "post_created"
                               → Fan-out workers → follows graph lookup
                                                 → push post_id into followers' Redis feeds
                                                   (skip celebrities and inactive users)
Read path:
Client → LB → Feed service → Redis feed cache (post IDs)
                           + recent posts of followed celebrities
                           → hydrate: post cache / posts DB, user cache
                           → rank/merge → return page + cursor
Media → CDN
```

### 7. Deep dives
- **Hydration:**
  - The feed holds only IDs.
  - Batch-fetch the post bodies and author profiles from caches (multi-get).
- **Pagination:** use a cursor (the last post ID or timestamp), because offsets break as new posts arrive.
- **Ranking:**
  - Start with reverse chronological order.
  - Later, a ranking service scores candidates (engagement, closeness to the author).
- **Deletes and edits:** check that a post still exists during hydration, and filter out deleted posts.
- **Unfollows:** filter at read time; clean up the feed cache lazily.
- **Feed cache size:**
  - Keep about 500 IDs per active user × 8 bytes × 300M users ≈ 1.2 TB (terabytes).
  - That fits in a Redis cluster.
- **Fan-out workers:**
  - Partition the work by author.
  - Monitor Kafka consumer lag.
  - Reaching followers within a few seconds is acceptable.

</details>

---

## Follow-up questions
1. A user with 80M followers posts. Walk through what happens on the write path and the read path.
2. How do you handle a user who hasn't logged in for 6 months?
3. How would you add "likes" counts to each post without overloading the database?
4. What data must be strongly consistent here, if any?

<details><summary>Answer sketches</summary>

1. Write: stored in the posts DB (database), no fan-out (celebrity). Read: each follower's feed service merges that celebrity's recent posts (served from a hot cache) with the user's pushed feed.
2. Skip them during fan-out. On login, rebuild their feed by pulling from the people they follow, then resume pushes.
3. Counters in Redis, incremented asynchronously through events and flushed to the database periodically. Approximate counts are fine.
4. Very little. Follow and unfollow should be read-your-writes for the user who acted; post creation must be durable. The feed itself is eventually consistent.
</details>

## Reflect
Did you clearly explain the push vs pull trade-off and reach the hybrid on your own? That's the core of this question.
