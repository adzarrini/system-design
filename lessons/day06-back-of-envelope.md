# Day 6: Back-of-Envelope Estimation

**Week 1: Building blocks · ~2 hours (weekend)**

## Why it matters
Estimates decide your design. 100 requests/sec fits on one server; 1M requests/sec needs sharding, caching and many servers. Interviewers want to see that you size the problem before choosing tools, and that you can do it quickly with round numbers.

## Learn

### 1. Numbers to memorize

**Latency (approximate):**
| Operation | Time |
|---|---|
| L1 (Level 1) cache read | 1 ns (nanoseconds) |
| Main memory read | 100 ns |
| Read 1 MB (megabytes) sequentially from memory | ~10 µs (microseconds) |
| SSD (Solid-State Drive) random read | ~100 µs |
| Read 1 MB sequentially from SSD | ~1 ms (milliseconds) |
| Round trip within a data center | ~0.5 ms |
| Read 1 MB sequentially from disk (HDD: Hard Disk Drive) | ~20 ms |
| Round trip US East ↔ West | ~70 ms |
| Round trip US ↔ Europe | ~150 ms |

**Takeaways:**
- Memory is about 1,000x faster than SSD.
- Network hops inside a data center are cheap; crossing continents is not.
- Avoid disk seeks, and avoid chatty cross-region calls.

**Powers of two and data sizes:**
- 2¹⁰ ≈ 1 thousand (KB: kilobytes), 2²⁰ ≈ 1 million (MB), 2³⁰ ≈ 1 billion (GB: gigabytes), 2⁴⁰ ≈ 1 trillion (TB: terabytes)
- Typical sizes:
  - A character: 1 byte (ASCII: American Standard Code for Information Interchange)
  - A UUID (Universally Unique Identifier): 16 bytes
  - A tweet-sized text: ~300 bytes
  - A photo: ~200 KB–2 MB
  - A minute of HD (High Definition) video: ~50–100 MB

**Time:**
- 1 day ≈ 86,400 s; round to **100,000 s** for quick math.
- 1 month ≈ 2.5M s; 1 year ≈ 30M s.

**Rough capacity of one machine** (just for sizing):
| Machine | Handles roughly |
|---|---|
| Web/app server | 1,000–10,000 simple requests/sec |
| Relational DB (database, single node) | ~1,000s of writes/sec, ~10,000s of reads/sec with good indexes |
| Redis | ~100,000+ operations/sec |

### 2. The estimation recipe
1. **Users:** daily active users (DAU).
2. **QPS (Queries Per Second):** actions per user per day × DAU ÷ 100,000 seconds.
   - **Peak QPS** ≈ 2–3x the average.
3. **Read:write ratio:** most products are read-heavy (10:1 to 100:1).
4. **Storage:** new items per day × size × retention. Add replication (×3).
5. **Bandwidth:** QPS × response size.
6. **Memory for a cache:** the 80/20 rule. Caching the hottest 20% of daily data serves most reads.

### 3. Worked example: a Twitter-like service
- **Assumptions:**
  - 200M DAU.
  - Each user posts 2 tweets a day and reads 100 tweets a day.
  - Each tweet is ~300 bytes of text.
  - 10% of tweets have a ~1 MB image.
- **Write QPS:** 200M × 2 ÷ 100K = **4,000 writes/sec** (peak ~10K).
- **Read QPS:** 200M × 100 ÷ 100K = **200,000 reads/sec** (peak ~500K).
- **Text storage:** 400M tweets/day × 300 B = 120 GB/day, ≈ 44 TB/year.
- **Image storage:** 40M images/day × 1 MB = 40 TB/day, ≈ 15 PB/year. This is the real cost, so it goes in object storage.
- **Conclusion:** the system is read-heavy (50:1), so focus on caching and how the feed is built. Media needs S3 (Simple Storage Service) + CDN (Content Delivery Network).

### 4. Tips
- **Round aggressively.** 86,400 → 100,000. Interviewers want order of magnitude, not precision.
- **State your assumptions out loud** and write them down.
- **End each estimate with a design decision.** For example: "200K reads/sec is too much for one database → cache plus read replicas."

## Exercise
Do each in under 5 minutes, writing down your assumptions:
1. **URL (Uniform Resource Locator) shortener:** 100M new URLs a month, 100:1 read:write. Write QPS, read QPS, and storage over 5 years at 500 bytes per record.
2. **Chat app:** 50M DAU, 40 messages a day each, 100 bytes per message. Messages/sec and storage per year.
3. **Photo sharing:** 10M DAU upload 1 photo a day (avg 2 MB), keep forever. Storage per year with 3x replication.
4. **Cache sizing:** you serve 1 billion reads a day across 100M unique items of 1 KB each. How much memory to cache the hottest 20%?

<details><summary>Answers (approximate)</summary>

1. ~40 writes/sec, ~4,000 reads/sec. 6B URLs × 500 B = 3 TB over 5 years.
2. 2B messages/day ≈ 20,000/sec (peak ~50K). 200 GB/day ≈ 73 TB/year.
3. 20 TB/day × 365 ≈ 7.3 PB/year; × 3 ≈ 22 PB (petabytes).
4. 20M items × 1 KB = 20 GB. That fits in a small Redis cluster.
</details>

## Check yourself
<details><summary>How many seconds in a day, rounded for interviews?</summary>
About 100,000 (actually 86,400).
</details>

<details><summary>Why multiply average QPS by 2–3x?</summary>
Traffic isn't flat. Peaks (evenings, events) can be several times the average, and you size for the peak, not the average.
</details>

## Read more
- Alex Xu Vol. 1, Ch. 2: "Back-of-the-envelope estimation"
- "Latency Numbers Every Programmer Should Know" (Jeff Dean; search the interactive version)
