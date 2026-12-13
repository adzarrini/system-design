#!/usr/bin/env python3
"""Bundle lessons and flashcards so the HTML pages work offline.

Run this after editing any lesson or cards.md:  python3 build.py

Writes:
  lessons.js             lessons/*.md and glossary.md, for index.html
  cards.js               cards.md, for flashcards.html
  flashcards-anki.txt    cards.md, as a file Anki can import (File → Import)
"""
import hashlib
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent


def build_lessons():
    lessons = {}
    for path in sorted((ROOT / "lessons").glob("day*.md")):
        match = re.match(r"day(\d+)-", path.name)
        if match:
            lessons[int(match.group(1))] = {"file": f"lessons/{path.name}", "md": path.read_text(encoding="utf-8")}
    glossary = (ROOT / "glossary.md").read_text(encoding="utf-8") if (ROOT / "glossary.md").exists() else ""
    (ROOT / "lessons.js").write_text(
        "window.LESSONS = " + json.dumps(lessons, ensure_ascii=False) + ";\n"
        + "window.GLOSSARY = " + json.dumps(glossary, ensure_ascii=False) + ";\n", encoding="utf-8")
    return len(lessons)


def parse_cards():
    """Parse cards.md: '## Day N: Topic' headings, then 'Q:' / 'A:' blocks."""
    cards, day, topic, card, field = [], None, "", None, None

    def finish():
        nonlocal card
        if card and card["q"].strip() and card["a"].strip():
            card["q"], card["a"] = card["q"].strip(), card["a"].strip()
            # Stable ID from the question text, so editing answers or reordering keeps progress.
            card["id"] = hashlib.sha1(card["q"].encode()).hexdigest()[:10]
            cards.append(card)
        elif card:
            raise SystemExit(f"cards.md: card on day {card['day']} is missing a Q or an A: {card['q'][:60]!r}")
        card = None

    for line in (ROOT / "cards.md").read_text(encoding="utf-8").splitlines():
        heading = re.match(r"^##\s+Day\s+(\d+)\s*:?\s*(.*)$", line)
        if heading:
            finish()
            day, topic = int(heading.group(1)), heading.group(2).strip()
        elif day is None:
            continue  # intro text before the first day
        elif line.startswith("Q:"):
            finish()
            card, field = {"day": day, "topic": topic, "q": line[2:].strip(), "a": ""}, "q"
        elif line.startswith("A:") and card:
            card["a"], field = line[2:].strip(), "a"
        elif card and line.strip():
            card[field] += "\n" + line.rstrip()
    finish()

    seen = {}
    for c in cards:
        if c["id"] in seen:
            raise SystemExit(f"cards.md: duplicate question on days {seen[c['id']]} and {c['day']}: {c['q'][:60]!r}")
        seen[c["id"]] = c["day"]
    return cards


def to_html(text):
    """Small Markdown subset for Anki: `code`, **bold**, '- ' bullets, line breaks."""
    out = []
    for line in text.split("\n"):
        s = html.escape(line.strip())
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        out.append("• " + s[2:] if s.startswith("- ") else s)
    return "<br>".join(out)


def build_cards():
    cards = parse_cards()
    (ROOT / "cards.js").write_text("window.CARDS = " + json.dumps(cards, ensure_ascii=False) + ";\n", encoding="utf-8")
    rows = ["#separator:tab", "#html:true", "#tags column:3"]
    for c in cards:
        tag = f"system-design day{c['day']:02d}"
        rows.append(f"{to_html(c['q'])}\t{to_html(c['a'])}\t{tag}")
    (ROOT / "flashcards-anki.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return len(cards)


if __name__ == "__main__":
    print(f"lessons.js: {build_lessons()} lessons")
    print(f"cards.js + flashcards-anki.txt: {build_cards()} cards")
