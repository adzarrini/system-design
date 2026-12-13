# System Design in 30 Days

A 4-week plan covering the fundamentals of system design, ending in interview practice.

## How to use it
1. **Open `index.html`** in your browser (double-click it). It works offline with no setup.
2. **Set your start date** at the top. Each day card then shows its date, and today's card is highlighted.
3. **Click "Open lesson →"** on a card to read that day's lesson. Use ← and → to move between days, and Esc to close.
4. **Tick the checkboxes** as you finish each task. Progress saves in your browser's local storage, so use the same browser each time.

You can also read the lessons directly as Markdown in `lessons/`, in VS Code or any editor.

**Acronyms:** each lesson spells out an acronym the first time it's used in that lesson, for example "TCP (Transmission Control Protocol)". Inside existing parentheses, square brackets are used instead. The full list is in `glossary.md`, or click **Glossary** on the plan page.

## Flashcards
Open **`flashcards.html`**, or click "Flashcards →" on the plan page, and do a few minutes of review each day.

- **Unlocking:** cards unlock as you reach each lesson, based on the plan's start date. Use the "Cards from" menu to choose different days.
- **Today's review:** cards that are due, plus up to 10 new cards a day (adjustable). Answer out loud, then press Space to reveal the answer, and grade yourself 1 (missed it) or 2 (got it).
- **Spaced repetition:** each card you get right moves up a box and comes back after 1, 3, 7, 14, then 30 days. A missed card goes back to box 1. Box 5 counts as mastered.
- **Practice anything:** shuffles every unlocked card without changing your schedule. Good before an interview.
- **Browse all:** search every card.

**Adding or editing cards:** edit `cards.md`, then run `python3 build.py`. Progress is tied to each card's question text, so editing an answer keeps your progress, but rewording a question makes it a new card.

**Using Anki instead:** in Anki, choose File → Import and pick `flashcards-anki.txt`. Cards are tagged `system-design` and `day01`–`day28`. Anki is free on Mac, Windows, Android and the web; the iPhone app is paid.

## Layout
| Week | Focus | Days |
|---|---|---|
| 1 | Building blocks: networking, load balancing, caching, CDNs and storage, APIs, estimation | 1–7 |
| 2 | Data: SQL vs NoSQL, indexing, replication, sharding, consistency, your consent store case study | 8–14 |
| 3 | Distributed patterns: queues, reliability, rate limiting and IDs, microservices, consensus, observability and security | 15–21 |
| 4 | Interview practice: URL shortener, rate limiter, news feed, chat, notifications, payments, mock interview | 22–28 |

Weekdays take about 75 minutes and weekends about 2 hours.

## Editing lessons
The pages read from `lessons.js` and `cards.js`, which are generated from `lessons/*.md`, `glossary.md` and `cards.md`. After editing either, run:

```
python3 build.py
```

## Main resources
- *Designing Data-Intensive Applications*, Martin Kleppmann (weeks 2–3)
- *System Design Interview* Vol. 1, Alex Xu (week 4)
- System Design Primer: https://github.com/donnemartin/system-design-primer
- Hello Interview / ByteByteGo for question walk-throughs
