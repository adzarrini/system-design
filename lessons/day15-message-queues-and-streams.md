# Day 15: Message Queues and Streams

**Week 3: Distributed systems patterns · ~75 min**

## Why it matters
Queues decouple services, absorb traffic spikes and move slow work out of the request path. "Put it on a queue" is one of the most useful moves in system design, but only if you can explain the delivery guarantees.

## Learn

### 1. Why use asynchronous messaging
- **Decoupling:** the producer doesn't need to know about consumers, or wait for them.
- **Buffering:** a spike of 100K requests becomes a queue that workers drain at a steady rate.
- **Reliability:** if a consumer crashes, messages wait in the queue instead of being lost.
- **Fan-out:** one event (for example "order placed") can trigger email, analytics and inventory updates independently.

**Rule of thumb:** if the user doesn't need the result to get their response (sending email, resizing images, generating reports), do the work asynchronously.

### 2. Queue vs log-based stream
| | Message queue | Log-based stream |
|---|---|---|
| Examples | RabbitMQ, AWS (Amazon Web Services) SQS (Simple Queue Service) | **Kafka**, AWS Kinesis, Pulsar |
| After a message is read | It's deleted (once acknowledged) | It stays, for the configured retention period |
| Consumers | Compete for messages (each message goes to one worker) | Each consumer group keeps its own position and reads everything |
| Replay | No | Yes: rewind the position |
| Ordering | Best effort (SQS FIFO [First In, First Out] queues keep order) | Ordered **within a partition** |
| Best for | Task queues, background jobs | Event streams, data pipelines, event sourcing, multiple independent consumers |

### 3. Kafka in depth
- **Topic:** a named stream of events, for example `payments`.
- **Partition:** a topic is split into partitions; each is an append-only, ordered log.
  - Messages with the **same key** go to the same partition, which keeps them in order. For example, key by `account_id`.
  - Partitions are how Kafka scales: more partitions allow more parallel consumers.
- **Offset:** a message's position within its partition. Consumers commit offsets to record their progress.
- **Consumer group:**
  - Each partition is read by exactly one consumer in the group.
  - Max parallelism = number of partitions.
  - Different groups read independently (analytics and billing can both read `payments`).
- **Replication:** each partition has a leader broker and followers.
  - `acks=all` plus `min.insync.replicas=2` → a write survives a broker failure.
- **Retention:** keep messages by time or size, or use **log compaction** to keep only the latest value per key.

### 4. Delivery guarantees
- **At-most-once:**
  - **How:** commit the offset first, then process.
  - **Risk:** a crash loses the message.
- **At-least-once:**
  - **How:** process first, then commit the offset.
  - **Risk:** a crash after processing but before committing means the message is processed again.
  - **This is the usual choice.**
- **Exactly-once:**
  - Hard in general.
  - Kafka offers it for read-process-write flows **within Kafka** (idempotent producers plus transactions).
  - When a step has outside side effects (charging a card, sending email), you get it in practice by combining **at-least-once delivery + idempotent consumers**.

**Making a consumer idempotent:**
- Track processed message IDs (identifiers) in a table with a unique constraint, and skip duplicates.
- Or make the operation naturally idempotent: "set status = shipped" instead of "increment counter".

### 5. Handling failures
- **Retries with backoff:** if processing fails, retry a few times with increasing delays.
- **Dead-letter queue (DLQ):** after N failures, move the message aside so it doesn't block the queue. Alert on it and inspect it manually.
- **Poison messages:** a message that always fails (for example, bad data). Without a DLQ it blocks its partition forever.
- **Backpressure:** if consumers fall behind, the queue grows ("consumer lag").
  - Monitor lag.
  - Scale consumers, up to the number of partitions.

### 6. Common patterns
- **Work queue:** API (Application Programming Interface) → queue → worker pool (image processing, emails).
- **Pub/sub fan-out:** one event, many subscribers. With SNS (Simple Notification Service) → several SQS queues, or Kafka with several consumer groups.
- **Event sourcing:** store every change as an event, and rebuild current state by replaying them. Ledgers work naturally this way.
- **Change data capture (CDC):** stream database changes into Kafka (with Debezium) to update caches, search indexes and data warehouses.

## Interview angle
- **When you add a queue, say three things:**
  1. **What the message contains.**
  2. **The delivery guarantee:** at-least-once.
  3. **How consumers handle duplicates:** idempotency.
- **If order matters, state the partition key:** "partition by `account_id` so each account's events are processed in order."

## Exercise
1. Design the asynchronous part of a photo upload: what's the message, which queue type, how many partitions, and what happens on failure?
2. Your consumer charges a credit card per message. Delivery is at-least-once. Write pseudocode that guarantees no double charges.
3. A Kafka topic has 6 partitions and a consumer group with 10 consumers. How many are active? What if you need more throughput?

<details><summary>Answers</summary>

2. Use the payment ID as the idempotency key. In one database transaction, insert into a `processed(payment_id)` table (unique) and record the charge. On a duplicate, skip. Also send an idempotency key to the card processor.
3. Only 6 are active; 4 sit idle. Increase the partition count. Note that this changes which partition each key maps to, so plan for it.
</details>

## Check yourself
<details><summary>Why does Kafka guarantee order only within a partition?</summary>
Each partition is an independent log, possibly on a different broker, and is read in parallel with the others. A global order would need a single partition, which would kill parallelism.
</details>

<details><summary>Why choose Kafka over SQS?</summary>
When several independent consumers need the same events, when you need replay (reprocessing after a bug fix) or long retention, or when you need ordered per-key processing at high throughput.
</details>

## Read more
- DDIA (Designing Data-Intensive Applications) Ch. 11: "Stream Processing" (first half)
- Confluent: "Kafka in a Nutshell" / Kafka introduction docs
