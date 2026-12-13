# Day 27: Design a Payment System

**Week 4: Interview practice · ~2 hours (weekend)**

This one matters most for fintech interviews like Plaid. Take **45 minutes** to design it yourself before reading the reference.

## The problem
Design the backend for an app where users pay merchants, like a simplified Stripe or Venmo. Users pay with a card or bank account; money lands in merchant balances, and merchants are paid out daily. Correctness matters more than anything else: no double charges, no lost money, and full auditability.

---

## Reference design
<details><summary>Show reference (after your attempt)</summary>

### 1. Requirements
- **Functional:**
  - Create a payment.
  - Charge through an external payment processor (PSP: Payment Service Provider).
  - Track payment status.
  - Refunds.
  - Merchant balances.
  - Daily payouts.
  - Transaction history.
- **Non-functional:**
  - **Exactly-once effects:** never charge twice, never lose a payment.
  - **Strong consistency** for balances.
  - **Auditability:** every money movement is recorded and never changed.
  - Availability matters, but **correctness comes first**. Show "processing" rather than guess.
  - Modest QPS (Queries Per Second), about 1,000 payments/sec at peak, so scale is not the hard part.

### 2. API
```
POST /v1/payments
Idempotency-Key: <uuid>
{amount: 5000, currency: "USD", payment_method_id, merchant_id}
→ 201 {payment_id, status: "pending" | "succeeded" | "failed"}

GET  /v1/payments/{id}
POST /v1/payments/{id}/refunds   (also idempotent)
```
- **Amounts are integers in minor units** (cents). Never use floats for money.

### 3. Core components
```
Client → API Gateway (auth, rate limit)
      → Payment Service ── Payments DB (Postgres): payments, idempotency_keys
            │  state machine: created → pending → succeeded/failed → (refunded)
            ├─► PSP adapter → external PSP (Stripe/Adyen/card networks, bank ACH)
            │         ◄── webhooks (async results), signed
            ├─► Ledger Service ── Ledger DB (append-only, double-entry)
            └─► Outbox → Kafka "payment_events" → notifications, analytics, risk
Payout job (daily) → reads merchant balances from ledger → PSP payouts
Reconciliation job → compares our ledger vs PSP settlement reports
```

### 4. Deep dives

**Idempotency, end to end** (Day 5)
1. The client sends an `Idempotency-Key`.
2. **First request:** insert `idempotency_keys(key, request_hash, payment_id, response)` with a unique constraint, in the same transaction that creates the payment row.
3. **Retry with the same key:** return the stored response.
4. **Same key with a different body:** return 422.
5. **Calls to the PSP:** pass our own `payment_id` as the PSP's idempotency key. If our call times out and we retry, the PSP doesn't charge twice.

**The payment state machine**
- `created → pending → succeeded | failed`, and later `→ refunded`.
- **Only allow valid transitions:** `UPDATE ... WHERE id=? AND status='pending'` (optimistic, Day 12).
- **Webhooks can arrive late, more than once, or out of order:**
  - Make the handler idempotent.
  - Ignore transitions that aren't allowed.
- **If the PSP call times out,** the outcome is unknown, so the payment stays `pending`. Then either:
  - Query the PSP by our ID (identifier), or
  - Wait for the webhook.
  - **Never guess.**

**Double-entry ledger**
- **Every money movement is recorded as entries that sum to zero.** Debits equal credits.
- **Example:** a user pays a merchant $50, and the platform keeps a $1.50 fee:
  ```
  txn_789:
    debit   customer_funds_receivable   5000
    credit  merchant_balance:m_12       4850
    credit  platform_fee_revenue         150
  ```
- **Entries are append-only:**
  - Never update or delete one.
  - **Corrections** are new reversing entries.
  - **Refunds** are new entries too.
- **Balances** are the sum of entries, which can be cached as a materialized balance updated in the same transaction.
- **Why use this structure:**
  - Auditable.
  - Self-checking: the sum of all entries must equal 0.
  - Matches how accountants and regulators think.

**Consistency between services**
- **Avoid dual writes** (updating the database, then publishing to Kafka separately): use the **transactional outbox** (Day 12).
- **Payment → ledger:**
  - Use a saga with idempotent steps (Day 18).
  - Or keep the payment status update and ledger entries in the same database transaction if they live in one database. That's simpler and often the right call.

**Reconciliation**
- **Daily:** compare our ledger with the PSP's settlement files.
- **Flag mismatches for investigation,** for example: charged but marked failed, or succeeded but never settled.
- **This catches what everything else misses.** Real payment systems always have it.

**Payouts**
- **Daily batch:** for each merchant, payout = available balance minus reserves.
- **Make each payout idempotent per merchant per day:** `payout_id = merchant_id + date`.
- **Record ledger entries** that move money from the merchant balance to "payouts in transit".

**Security and compliance**
- **Never store raw card numbers:**
  - Use the PSP's tokens.
  - This keeps the system out of most PCI (Payment Card Industry) requirements.
- **Encrypt PII (Personally Identifiable Information).**
- **Verify webhook signatures** (Day 20).
- **Audit logs.**
- **A fraud/risk check** before charging (a Plaid Signal-style risk score).

### 5. What to say about scale
- **1,000 TPS (Transactions Per Second) fits on a well-tuned Postgres primary,** with replicas for reads.
- **Shard by `merchant_id`** later if needed.
- **The hard problems are correctness and failure handling, not throughput.** Say this explicitly.

</details>

---

## Follow-up questions
1. The PSP call times out. The user taps "Pay" again. Walk through exactly what happens.
2. A webhook says "succeeded" for a payment we have marked "failed". What do you do?
3. Why are floats dangerous for money? What do you use instead?
4. How would you design "split a bill among 5 friends" on top of this?
5. How does Plaid fit into a system like this? *(Hint: account linking, bank account verification (Auth), balance checks before ACH [Automated Clearing House], and ACH risk scoring (Signal).)*

<details><summary>Answer sketches</summary>

1. The first request created payment P (pending) with key K and called the PSP with P's ID. The retry with key K returns the stored "pending" response, not a new charge. A background job queries the PSP for P, or the webhook arrives, and the status resolves. The client polls `GET /payments/P`.
2. Treat the PSP as the source of truth for the charge. Flag it in reconciliation, move the state to succeeded if that's valid (or start an investigation), add the ledger entries, and alert. It shows a bug or a race condition.
3. Binary floats can't represent 0.1 exactly, so rounding errors accumulate. Use integers in minor units, or decimal types.
4. Five payments (one per friend) grouped under a parent "split" object, each idempotent, plus ledger entries that credit the payer as each friend's payment succeeds.
5. It covers linking and verifying bank accounts, checking balances to avoid failed ACH payments (NSF: Non-Sufficient Funds), and scoring ACH return risk before releasing funds.
</details>

## Reflect
Did you cover idempotency end to end, the state machine with unknown outcomes, the ledger, and reconciliation? Those four topics are the core of this question.
