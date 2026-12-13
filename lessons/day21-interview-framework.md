# Day 21: The Interview Framework and Week 3 Review

**Week 3: Distributed systems patterns · ~2 hours (weekend)**

## Why it matters
Knowing the concepts is half the job. The other half is running a 45-minute interview: steering the conversation, managing time and explaining trade-offs. You'll use today's framework for every design in Week 4.

## Part 1: Week 3 review (30 min)
Answer out loud without notes:
1. Queue vs log-based stream: when would you use Kafka? (Day 15)
2. How do you get exactly-once effects with at-least-once delivery? (Day 15)
3. Why add jitter to retries? What are the three states of a circuit breaker? (Day 16)
4. Token bucket: how does it work? Snowflake ID (identifier): what are its parts? (Day 17)
5. What's a saga, and what's a compensating action? (Day 18)
6. Why are Redis locks unsafe for correctness? What fixes it? (Day 19)
7. What are the four golden signals? What's an error budget? (Day 20)

## Part 2: The framework (45 min to study, then use forever)

### The 45-minute timeline
| Time | Step | What you do |
|---|---|---|
| 0–5 | **1. Requirements** | Clarify what to build. **Don't skip this.** |
| 5–8 | **2. Estimates** | QPS (Queries Per Second), storage, bandwidth, only as much as affects decisions |
| 8–13 | **3. API (Application Programming Interface) and data model** | Core endpoints and main entities |
| 13–25 | **4. High-level design** | Boxes and arrows that satisfy every functional requirement |
| 25–40 | **5. Deep dives** | 2–3 hardest parts: scaling, consistency, failures |
| 40–45 | **6. Wrap-up** | Bottlenecks, monitoring, what you'd improve |

### Step 1: Requirements
**Functional:** what users can do. Limit it to 3–4 core features and confirm with the interviewer:
> "So the core is: post a tweet, follow users, view home timeline. I'll set aside search and DMs (Direct Messages) unless you'd like them in scope."

**Non-functional:** what makes it hard. Ask about:
- Scale (users, requests/sec, data size)
- Latency targets
- Availability vs consistency (which matters more here?)
- Read-heavy or write-heavy?
- Durability (can we ever lose data?)

### Step 2: Estimates
- **Keep it quick,** and connect each number to a decision.
- **Example:** "500K reads/sec, so we need a cache, and this is read-heavy, so precomputing the feed makes sense."

### Step 3: API and data model
- **API:** 3–5 endpoints.
- **Data model:** tables or entities with their key fields.
- **Choose the database** and say why.

### Step 4: High-level design
- **Start simple:** client → LB (Load Balancer) → service(s) → DB/cache.
- **Walk through each functional requirement** as a request flowing through the diagram.
- **Get a complete, working design on the board** before optimizing.

### Step 5: Deep dives
- **Choose the 2–3 most interesting parts,** or ask: "Which part would you like me to dive into?"
- **Typical topics:**
  - Scaling the hot path (cache, shard, precompute).
  - Consistency (where does it matter?).
  - Failure handling (what if X dies?).
  - Hot spots (celebrity users, viral content).
- **Always state trade-offs:** "Option A gives X but costs Y. Given our requirement Z, I'd choose A."

### Step 6: Wrap-up
- Name the remaining bottlenecks and how you'd address them.
- What you'd monitor (Day 20).
- How it evolves at 10x scale.

### Behaviors interviewers reward
- **Think out loud.** Silence gives them nothing to evaluate.
- **Drive the session, but check in:** "Does this direction make sense, or would you like me to focus elsewhere?"
- **Prefer simple first:** "One Postgres instance handles this; I'd only shard when we hit X."
- **Use your real experience:** "At Salesforce we hit exactly this with HBase hot regions, and we…"
- **Don't name-drop technologies without reasons.** "Kafka" alone isn't an answer; "Kafka, because we need replay and multiple consumers" is.

### Common mistakes
- Jumping into the design without clarifying requirements.
- Going deep too early, before there's a full design on the board.
- Spending 15 minutes on estimates.
- Designing for Google scale when the requirements say 10K users.
- Never mentioning failure or trade-offs.

## Part 3: Practice run (30 min)
Run the full framework on **"Design a web crawler"**, timed to 30 minutes. Focus on following the steps rather than getting it perfect.

**Hints, only if stuck:**
- **URL (Uniform Resource Locator) frontier:** a queue of URLs to fetch, prioritized, with a per-domain limit so you're polite to each site.
- **Seen sets:** deduplicate both URLs and page content (content hashes).
- **Fetchers:** distributed workers.
- **Rules:** respect `robots.txt`.
- **Storage:** raw pages in object storage.
- **Scaling:** partition the URL frontier by domain.

## Check yourself
- Can you list the 6 steps and their time budgets from memory?
- Do you have 2–3 personal stories ready to bring in naturally (caching, consent store, monolith extraction)?
