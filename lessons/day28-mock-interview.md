# Day 28: Mock Interview and Next Steps

**Week 4: Interview practice · ~2 hours (weekend)**

## Why it matters
Practicing alone is different from performing for an interviewer who interrupts, pushes back and changes the requirements. One realistic mock shows you more about your gaps than three more solo designs.

## Part 1: The mock (60 min)
**Options, best first:**
1. **A friend or former colleague** who has run system design interviews. Ask them to play a tough interviewer.
2. **Peer platforms:** Pramp (free, peer-to-peer); interviewing.io or Hello Interview (paid, real interviewers).
3. **Solo:** record your screen and voice, and work through it out loud with a strict 45-minute timer.

**Choose a question you haven't practiced**, so you can't recite an answer:
- Design a ride-sharing service (Uber)
- Design a distributed job scheduler
- Design a typeahead/autocomplete service
- Design Dropbox / file sync
- **Fintech:** design a system to link bank accounts and sync transactions daily for 100M accounts (close to Plaid's core business)

**Interviewer instructions** (share these with your partner):
- After the high-level design, ask: "What happens if [the database / the cache / a region] goes down?"
- Change one requirement midway, for example: "Now it needs to work in 3 regions."
- Ask "why?" about at least 3 technology choices.
- Score the candidate with the rubric below.

## Part 2: Scorecard (15 min)
Rate yourself (or have your partner rate you) 1–4 on each:

| Area | What "4" looks like |
|---|---|
| Requirements | Asked focused questions, set scope, stated non-functional needs |
| Estimates | Quick, rounded, and each number tied to a decision |
| High-level design | A complete working design early; every requirement shown as a request flow |
| Deep dives | Chose the hard parts, explained trade-offs, sized things |
| Failures and edge cases | Covered failures, retries, idempotency, hot spots |
| Communication | Thought out loud, checked in, steered the conversation, managed time |
| Experience | Brought in real experience naturally (HBase, caching, the monolith extraction) |

**Any score of 1–2:** go back to the related lesson and redo one design focused on it.

## Part 3: Build your cheat sheet (15 min)
Make a one-page cheat sheet for the morning of each interview, with:
- **The 6-step framework** and its time budget (Day 21)
- **Key latency numbers** and estimation shortcuts (Day 6)
- **Your 3 stories** in one line each: caching (99% fewer queries), Global Consent Store (HBase source of truth), Data Mask extraction (Python/S3)
- **Your top 10 trade-offs**, for example:
  - SQL (Structured Query Language) vs NoSQL (Not Only SQL)
  - Push vs pull fan-out
  - Strong vs eventual consistency
  - Cache-aside vs write-through
  - Sync vs async
  - Kafka vs SQS (Simple Queue Service)
  - Fail open vs fail closed
  - Monolith vs microservices
  - Random vs sequential IDs (identifiers)
  - 301 vs 302

## Part 4: What's next
After this month you'll have the fundamentals. To keep improving:
- **Do 2 designs a week** from Alex Xu Vol. 2 or Hello Interview's question list.
  - **Fintech-focused:** digital wallet, stock exchange, ad click aggregation, hotel reservation.
- **Finish DDIA (Designing Data-Intensive Applications),** especially Ch. 8–12.
- **Read engineering blogs** from companies you're applying to: Plaid, Stripe, Uber, Netflix, Discord.
- **Before each company's interview:**
  - Read their product docs.
  - Design one system that resembles their core product.
  - **For Plaid:** bank account linking and transaction sync, plus webhooks to developers.

## Check yourself
- Did you finish a complete design within 45 minutes?
- Did you handle the requirement change without starting over?
- Could you explain why you chose each technology?

Congratulations on finishing the month.
