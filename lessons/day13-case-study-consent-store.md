# Day 13: Case Study: Your Global Consent Store

**Week 2: Data and databases · ~2 hours (weekend)**

## Why it matters
"Tell me about a system you designed" comes up in almost every senior interview, and it's often a full round on its own. The Global Consent Store is your best answer: you owned the Apache HBase layer, and it was the single source of truth across multi-cloud environments. Today you turn it into a clear, well-practiced story, and you use this week's concepts to analyze it.

> Only describe what's true and what you can share. Leave out anything confidential (internal names, exact numbers you can't share). "Tens of millions of records" is fine if it's accurate.

## Part 1: Reconstruct the system (45 min)
Draw the architecture on paper or in Excalidraw. Answer each question; write "don't remember" where that's true.

**Context**
- What problem did it solve? (For example: one place to record and look up whether a person consented to each use of their data, so every Salesforce product and cloud respects it.)
- Who wrote to it, and who read from it? Which services, and how often?
- Rough scale: number of records, reads/sec, writes/sec, latency targets.

**Data model**
- What was a consent record? (Fields such as subject ID [identifier], purpose, channel, status, timestamp, source.)
- **Row key design:**
  - What was the row key, and why?
  - How did you avoid hot spots?
  - Did you salt or hash the key?
- **Column families:**
  - What were they?
  - Did you keep history (HBase cell versions), or overwrite the current value?

**Consistency and replication** (Days 10 and 12)
- How did data replicate between clouds or environments?
- Synchronous or asynchronous? Was there one writer, or several?
- What happened during a network partition between environments: did you favor consistency or availability?
- How did you handle two updates to the same person's consent at nearly the same time?

**Operations**
- How did you monitor it (Splunk, Grafana)? Which alerts mattered?
- Backups and restore? Schema or row key migrations?
- What went wrong in production, and what did you learn?

## Part 2: Analyze it with this week's concepts (30 min)
Write a short answer to each:
1. **Why HBase?** Compare it with Postgres and Cassandra for this use case (Day 8). A likely angle: strongly consistent single-row operations, fast lookups by row key, and a horizontally scalable write path.
2. **What would break at 10x the scale?** Hot regions? Compaction load? Cross-cloud replication lag?
3. **Where could a consistency bug cause a compliance violation?** How did (or would) you prevent it?
4. **If you rebuilt it today, what would you change?**

## Part 3: Build the story (30 min)
Use this structure. Aim for **3 minutes** in total, then let the interviewer ask follow-ups.

1. **Context (30 s):** "Salesforce needed one source of truth for customer consent across multiple clouds…"
2. **My role (15 s):** "I owned the Apache HBase data layer: I designed and managed the database."
3. **Key decisions (90 s):** 2–3 decisions with trade-offs. For example:
   - Row key design and how it avoided hot spots.
   - How consistency was handled across clouds.
   - How you made it reliable to run (monitoring, backups).
4. **Result (30 s):** scale, reliability, who relies on it, what it enabled.
5. **Reflection (15 s):** one thing you learned or would do differently.

## Part 4: Practice (15 min)
- **Record yourself** telling the story, and listen back.
- **Prepare for likely follow-ups:**
  - "Why not a relational database?"
  - "How did you handle a region server failure?"
  - "What was the hardest bug?"
  - "How did you test it?"
- **Prepare a second, shorter story** about Custom Libraries: leading a feature end to end, now used by thousands of customers.

## Check yourself
- Can you explain the row key and why it avoids hot spots in under 30 seconds?
- Can you say whether the system favored consistency or availability during partitions, and justify it for consent data?
- Can you name one thing you'd change today?
