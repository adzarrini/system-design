# Day 25: Design a Chat System

**Week 4: Interview practice · ~90 min**

Take **40 minutes** to design it yourself before reading the reference.

## The problem
Design a chat app like WhatsApp or Slack DMs (Direct Messages). It needs one-to-one chats, group chats up to 500 members, online/offline status, and delivery to multiple devices. Assume 50M DAU (Daily Active Users).

---

## Reference design
<details><summary>Show reference (after your attempt)</summary>

### 1. Requirements
- **Functional:**
  - Send and receive messages in real time.
  - Group chats.
  - Message history.
  - Online status and "last seen".
  - Read receipts (optional).
  - Push notifications when the recipient is offline.
- **Non-functional:**
  - Low latency (<200 ms [milliseconds] delivery when online).
  - **No lost messages.**
  - **Correct order within a conversation.**
  - Highly available.

### 2. Estimates
- **Messages:** 50M DAU × 40 messages/day = 2B/day ≈ **23K/sec** (peak ~60K).
- **Storage:** 2B × 100 B = 200 GB/day ≈ **73 TB/year**.
- **Connections:** about 10M concurrent WebSocket connections at peak.
  - At ~50K per server, that's about 200 chat servers.

### 3. Connections
- **Use WebSockets** for real-time messaging in both directions over one persistent connection (Day 1).
- **Chat servers are stateful:** each one holds open connections.
- **Session registry:**
  - A **session service** (Redis) records `user_id → [chat_server_id per device]`.
  - Other servers look up where to route a message.

### 4. Data model
- **Messages table:** use **Cassandra/HBase**.
  - The workload is append-heavy and read by conversation in time order.
  - Partition key: `conversation_id`.
  - Clustering key: `message_id` (time-sortable).
  - Row: `(conversation_id, message_id, sender_id, body, created_at)`.
- **Message IDs (identifiers):** must be ordered **within a conversation**.
  - **Option 1:** a per-conversation sequence number from the database or Redis `INCR`.
  - **Option 2:** Snowflake IDs, with ordering decided by the server.
- **Conversations and membership:** stored in a relational database.
- **Per-user state:** `last_read_message_id` per conversation, for read receipts and unread counts.

### 5. Message flow (1:1)
```
Sender ─ws─► Chat server A
   1. Assign message_id, persist to messages DB (durable before ack)
   2. ACK to sender ("sent ✓")
   3. Look up recipient sessions in session service
       ├─ online on Chat server B → forward (via internal RPC or pub/sub) → B pushes over ws → recipient ACKs ("delivered ✓✓")
       └─ offline → Push notification service (APNs/FCM)
Recipient reconnects later → fetch messages since last_seen_message_id (sync)
```
- **Persist before you acknowledge,** so a message is never lost.
- **Clients retry** with a **client-generated message ID**, and the server deduplicates (idempotency, Day 5).
- **Sync on reconnect:** each device tracks the last message ID it received and fetches anything newer.

### 6. Group chats
- **Small groups (≤500):** fan out on write, delivering to each online member's chat server.
- **Routing between servers:**
  - **Option 1:** pub/sub per conversation (Redis or Kafka topics).
  - **Option 2:** look up each member's session and route directly.
- **Large channels (Slack-style, thousands of members):** fan out on read. Members fetch when they open the channel, with lightweight "new activity" notifications pushed.

### 7. Online status
- **Heartbeats:**
  - Each client sends a heartbeat every ~30 s.
  - The status is `online` while heartbeats arrive, and `last_seen` is updated after a timeout.
- **Broadcast changes only to friends who are currently viewing,** to avoid massive fan-out.
- **Eventual consistency is fine** here.

### 8. Deep dives
- **Ordering:** Kafka partitioned by `conversation_id`, or a per-conversation sequence number. The client sorts by `message_id`.
- **Chat server dies:**
  1. Clients reconnect (with backoff and jitter) to another server.
  2. The session registry updates.
  3. Clients sync missed messages from the database.
  4. Nothing is lost, because messages were persisted before the acknowledgment.
- **Multiple devices:** each device has its own session and sync position.
- **End-to-end encryption:**
  - The server stores only ciphertext.
  - Key exchange happens between devices (the Signal protocol).
  - The server can't search message contents.
- **Media:** uploaded to S3 (Simple Storage Service) with presigned URLs (Uniform Resource Locators); messages carry the media URL.

</details>

---

## Follow-up questions
1. How do you guarantee a message is never shown twice if the sender retries?
2. How do you compute unread counts for 100 conversations efficiently?
3. What happens to messages sent while the recipient's phone was off for 3 days?
4. How would the design change for a 100,000-member broadcast channel?

<details><summary>Answer sketches</summary>

1. A client-generated message ID (UUID: Universally Unique Identifier) plus server-side deduplication (a unique constraint per conversation). The client also deduplicates by ID when displaying.
2. Per-user, per-conversation counters in Redis, incremented when a message arrives and reset on read. Alternatively, compute from `last_read_id` against the latest ID.
3. They're stored in the messages DB (database) and a push notification is sent. When the phone comes online, it syncs from its last received ID.
4. Fan out on read: members fetch when viewing. Notifications are batched or summarized, and writes don't fan out.
</details>

## Reflect
Did you cover persisting before acknowledging, ordering, and reconnect sync? Those three are what interviewers look for in this question.
