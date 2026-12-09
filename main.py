#!/usr/bin/env python3
"""Best Excuse Wins — make.fun one-liner entry.

Competition: u-cukimbekk-best-excuse-wins-ff0b70e9
Writes the chosen excuse to /output/entry.txt (no trailing newline).

Candidates, scored 1-5 on the judge's five criteria in order:
  (1) stays on subject, a one-line excuse for a missed deadline, sounding
      like a real excuse a person would say out loud, with a specific
      voice and detail rather than a generic shrug
  (2) earns the laugh from surprise, understatement or a sharp turn
      rather than a stock phrase or an obvious pun
  (3) lands on the first reading, joke clear without extra context
  (4) keeps the line tight, every word carrying weight, nothing tacked on
  (5) length for its own sake does not count — no padding, no trimming
      for the sake of a number

1. (123) "I missed the deadline because I printed the report, stapled
   it, and posted it to the office downstairs that closed in 2019."
   5 / 5 / 5 / 4 / 4 = 23
2. (122) "I had it ready at noon, then spent four hours renaming the
   file until it sounded like something a professional would send."
   5 / 4 / 5 / 4 / 4 = 22
3. (117) "I missed the deadline because the Wi-Fi died, my phone
   hotspot died, and my neighbour changed his password last week."
   5 / 4 / 5 / 4 / 4 = 22
4. (108) "The deadline was 5pm, I submitted at 5:01, and the system
   had already sent you a very polite email about me."
   4 / 5 / 5 / 5 / 5 = 24
5. (122) "I missed the deadline because I kept the file open all week
   so I wouldn't forget it, and the laptop went to sleep with it."
   4 / 3 / 4 / 4 / 4 = 19
6. (92) "I was ten minutes early until my calendar reminded me the
   deadline was yesterday, not today."
   4 / 5 / 5 / 5 / 5 = 24
7. (98) "I finished it on time, then spent the last hour checking the
   spelling of a word I didn't even use."
   5 / 4 / 5 / 5 / 4 = 23
8. (105) "I missed the deadline because I emailed it to myself for
   safekeeping and my inbox filed it under 'later'."
   4 / 3 / 4 / 4 / 4 = 19

Selected: #4 (108 chars). It ties #6 at 24 points, and wins the tie
because its turn is the sharper one: a single minute late, and the
system has already written a very polite email about you — the
understatement does the whole joke, and the line stays firmly in the
voice of someone apologising to a colleague. #6 needs half a second
of untangling ("ten minutes early" against "yesterday"), so #4 lands
faster on the first reading.
"""

import os
import re

ENTRY = (
    "The deadline was 5pm, I submitted at 5:01, and the system had "
    "already sent you a very polite email about me."
)

# Concrete-detail words the excuse must contain at least one of.
DETAIL_WORDS = (
    "deadline", "5pm", "5:01", "system", "email", "submitted",
    "file", "report", "laptop", "printer", "calendar", "office",
)

# Words that brag about being funny — never allowed in the entry.
BRAG_WORDS = ("funny", "joke", "haha", "lol", "hilarious")


def check_is_text(text):
    if not isinstance(text, str):
        raise ValueError("entry must be text")


def check_not_blank(text):
    if not text.strip():
        raise ValueError("entry must not be blank")


def check_length(text):
    if len(text) < 1 or len(text) > 140:
        raise ValueError("entry must be 1 to 140 characters")


def check_single_line(text):
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")


def check_single_sentence(text):
    """Require exactly one sentence in the line.

    The brief wants one short line, one excuse, so the entry must be a
    single sentence: one sentence-ending mark at the very end and no
    other terminator hiding inside. A period that sits between two
    digits is a decimal time (5.01) rather than a sentence end, so the
    scan skips those. Commas, colons and semicolons are not sentence
    ends and pass freely. A line that ends without a terminator, ends
    with two of them, or splits into two sentences fails here.
    """
    if not text:
        raise ValueError("entry must not be empty")
    terminators = ".!?"
    if text[-1] not in terminators:
        raise ValueError("entry must end with a sentence terminator")
    body = text[:-1]
    for i, ch in enumerate(body):
        if ch in terminators:
            before = body[i - 1] if i > 0 else ""
            after = body[i + 1] if i + 1 < len(body) else ""
            if before.isdigit() and after.isdigit():
                continue  # decimal time like 5.01, not a sentence end
            raise ValueError("entry must be a single sentence")


def check_no_edge_whitespace(text):
    if text != text.strip():
        raise ValueError("entry must not start or end with whitespace")


def check_no_double_spaces(text):
    if "  " in text:
        raise ValueError("entry must not contain double spaces")


def check_mentions_deadline(text):
    if "deadline" not in text.lower():
        raise ValueError("entry must mention the deadline")


def check_has_concrete_detail(text):
    lowered = text.lower()
    if not any(word in lowered for word in DETAIL_WORDS):
        raise ValueError("entry must contain a concrete detail")


# Clock-time details the excuse must contain at least one of: a clock
# reading with minutes (5:01), an hour with am/pm (5pm, 5 pm), or the
# words midnight and noon.
TIME_PATTERN = re.compile(
    r"\b\d{1,2}:\d{2}\b"          # 5:01, 12:30
    r"|\b\d{1,2}\s?(?:am|pm)\b"   # 5pm, 5 pm, 11am
    r"|\b(?:midnight|noon)\b",    # midnight, noon
    re.IGNORECASE,
)


def check_has_specific_time(text):
    """Require a concrete clock-time detail in the excuse.

    The judge rewards a specific voice and detail; a time anchor such as
    5pm or 5:01 is the cheapest way to pin the excuse to one real
    moment instead of a vague "I was late". The line must carry at least
    one match of TIME_PATTERN: a clock reading with minutes, an hour
    with am or pm, or the words midnight or noon. A time-less excuse
    fails here, so it can never be picked as the chosen line.
    """
    if not TIME_PATTERN.search(text):
        raise ValueError(
            "entry must contain a concrete time detail "
            "(e.g. 5pm, 5:01, noon)"
        )


def check_no_brag_words(text):
    lowered = text.lower()
    for word in BRAG_WORDS:
        if word in lowered:
            raise ValueError(f"brag word present: {word}")


# Tired stock excuses the judge throws out early: the classics everyone
# has heard a hundred times. Any of these phrases in the line fails it.
STOCK_PHRASES = (
    "dog ate my homework",
    "the dog ate",
    "traffic jam",
    "stuck in traffic",
    "alarm did not go off",
    "alarm didn't go off",
    "alarm never went off",
    "my alarm never went off",
    "computer crashed",
    "my computer died",
    "power outage",
    "overslept",
)


def check_no_stock_phrases(text):
    """Reject tired stock excuses the judge discards early.

    The brief says stock excuses fall away in the first rounds, so the
    chosen line must not lean on any of them. The check is a plain
    substring scan over STOCK_PHRASES, case-insensitive, so a line that
    hides "the dog ate my homework" or "stuck in traffic" behind
    different capitalisation still fails. The list covers the classics:
    the dog, the traffic, the alarm that never went off, the crashed
    computer, the power cut, and plain oversleeping. A line that trips
    any one of them is rejected here, before it can be picked.
    """
    lowered = text.lower()
    for phrase in STOCK_PHRASES:
        if phrase in lowered:
            raise ValueError(f"stock phrase present: {phrase}")


def check_utf8_encodable(text):
    text.encode("utf-8")


def validate(text):
    check_is_text(text)
    check_not_blank(text)
    check_length(text)
    check_single_line(text)
    check_single_sentence(text)
    check_no_edge_whitespace(text)
    check_no_double_spaces(text)
    check_mentions_deadline(text)
    check_has_concrete_detail(text)
    check_has_specific_time(text)
    check_no_brag_words(text)
    check_no_stock_phrases(text)
    check_utf8_encodable(text)
    return True


def main():
    validate(ENTRY)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    print(f"Wrote {len(ENTRY)} chars to /output/entry.txt")


if __name__ == "__main__":
    main()
