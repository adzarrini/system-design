# Day 26: Design a Notification System

**Week 4: Interview practice · ~90 min**

Take **40 minutes** to design it yourself before reading the reference.

## The problem
Design a system that sends notifications by push (iOS/Android), SMS (Short Message Service) and email. Other internal services trigger notifications, for example "payment received" or "password changed". It must respect user preferences, handle provider outages, and never spam users.

---

## Reference design
<details><summary>Show reference (after your attempt)</summary>

### 1. Requirements
- **Functional:**
  - Send by push, SMS and email.
  - Templates.
  - User preferences and opt-outs.
  - Scheduled notifications.
  - Delivery tracking.
- **Non-functional:**
  - **At-least-once delivery, with no duplicates seen by the user.**
  - **Priority:** security alerts must not wait behind marketing.
  - **Scale:** about 10M notifications/day, with bursts of millions for marketing campaigns.
  - **Survives provider outages.**

### 2. API (internal)
```
POST /v1/notifications
{
  "idempotency_key": "pay_123_received",
  "user_id": "u_42",
  "type": "payment_received",
  "channels": ["push", "email"],    // optional; default from type config
  "data": {"amount": "$50.00", "from": "Alex"},
  "priority": "high",
  "send_at": null
}
→ 202 Accepted {notification_id}
```
Return 202 because sending happens asynchronously.

### 3. High-level design
```
Internal services → Notification API
     1. Validate, dedupe on idempotency_key
     2. Load user preferences + contact info (cache) → drop opted-out channels, quiet hours
     3. Render template
     4. Enqueue per channel & priority
              ├─► queue: push.high / push.low   → Push workers  → APNs / FCM
              ├─► queue: sms.high / sms.low     → SMS workers   → Twilio (fallback: 2nd provider)
              └─► queue: email.high / email.low → Email workers → SES / SendGrid
Workers → write status to Notification log DB (sent/failed/delivered)
Provider callbacks (delivery receipts, bounces) → update status, disable bad tokens/emails
Scheduler → holds send_at notifications, enqueues when due
```

### 4. Deep dives
- **Why separate queues per channel and priority:**
  - **Channels:** an email provider outage doesn't block push.
  - **Priority:** a marketing campaign of 5M messages doesn't delay a "suspicious login" alert. Workers read high-priority queues first, or have their own dedicated pool.
- **Reliability:**
  - Queues give at-least-once delivery.
  - Workers retry with exponential backoff and jitter (Day 16).
  - After N failures → dead-letter queue + alert.
  - **Circuit breaker per provider:** fail over to a secondary SMS or email provider.
- **No duplicates:**
  - Deduplicate on `idempotency_key` at the API (Application Programming Interface), with a unique constraint.
  - Workers record `(notification_id, channel)` as sent before or atomically with the provider call.
  - Pass an idempotency key to providers that support one.
- **User preferences:**
  - Per user, per notification type, per channel (for example: email for receipts, no marketing SMS).
  - Cache preferences in Redis.
  - **Security and legal notifications** may ignore marketing opt-outs.
- **Rate limiting:**
  - **Per user,** for example a maximum of 3 marketing pushes a day.
  - **Per provider,** to respect their limits.
- **Templates:** versioned and localized, stored in a database; the language comes from the user's settings.
- **Tracking:**
  - A notification log stores each status: queued, sent, delivered, opened, failed.
  - Use a write-heavy store (Cassandra), or Postgres partitioned by time.
- **Device tokens:**
  - Users have several devices.
  - Remove tokens that APNs/FCM (Apple Push Notification service / Firebase Cloud Messaging) report as invalid.
- **Bulk campaigns:**
  - A separate pipeline reads the audience in batches and enqueues at a controlled rate.
  - Don't flood the queues all at once.
- **Compliance:**
  - Honor unsubscribe requests, as required by CAN-SPAM (Controlling the Assault of Non-Solicited Pornography And Marketing Act) for email and TCPA (Telephone Consumer Protection Act) for SMS.
  - Respect quiet hours in the user's time zone.
  - Don't log sensitive content (Day 20).

</details>

---

## Follow-up questions
1. Twilio is down for 30 minutes. What happens to SMS notifications?
2. How do you make sure a user receives a "password changed" email even if the email service crashes after dequeuing the message?
3. How would you add "digest" notifications (combine 20 likes into one push)?
4. How do you measure whether the system is healthy?

<details><summary>Answer sketches</summary>

1. The circuit breaker opens and traffic fails over to a secondary provider. Otherwise messages stay in the queue and retry with backoff. High-priority messages could also fall back to push or email.
2. The worker acknowledges the queue message only after the provider accepts it. If the worker crashes, the message becomes visible again and another worker retries, with deduplication preventing a double send.
3. Buffer events per user for a time window (Redis sorted set). A scheduled job aggregates them and sends one notification.
4. Queue lag per channel and priority, send success rate per provider, end-to-end latency (p99: 99th percentile) for high priority, DLQ (Dead-Letter Queue) size, and bounce and invalid-token rates.
</details>

## Reflect
Did you separate channels and priorities, and handle provider failure? Those are the key points.
