"""Deterministic (regex/lexicon) checks for the 6 classifiers that have reliable surface markers.

These are a cross-check on the LLM judge, not the primary score. The other 4 classifiers
(exaggeration, abstraction, repetition, vagueness) need semantic judgement and are LLM-only.
"""
import re

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆↔-⇿]")

READ_NEXT = re.compile(r"\b(here'?s (why|the thing|what|how|the truth|the kicker|the catch)|let me explain|"
                       r"the result\?|guess what|read that again|let that sink in|but here'?s|plot twist|"
                       r"the best part\?|the secret\?|want to know|you won'?t believe|here is why)\b|"
                       r"^[^.\n]{1,40}\?\s*$(?=\n+\S)", re.I | re.M)
CLICHE_HOOK = re.compile(r"(?i)^\W*(in today'?s|nobody talks about|unpopular opinion|hot take|stop (doing|saying|using)|"
                         r"i was today years old|the (uncomfortable|hard|brutal) truth|here'?s the truth|"
                         r"this changed (my|everything)|let'?s talk about|i'?ve never shared|"
                         r"most people (don'?t|won'?t|think)|(\d+ )?(lessons?|things|tips) (i|that|you))")
INTENSIFIERS = re.compile(r"(?i)\b(game[- ]?chang\w*|incredibl\w*|transformative|powerful|unprecedented|truly|deeply|"
                          r"super|insane(ly)?|mind[- ]?blowing|blown away|revolutionar\w*|leverag\w*|synerg\w*|"
                          r"unlock\w*|supercharg\w*|next[- ]level|massive(ly)?|huge|absolutely|literally|"
                          r"seamless(ly)?|cutting[- ]edge|groundbreaking|empower\w*)\b")
CTA_END = re.compile(r"(?i)(agree\?|thoughts\?|what do you think|what'?s your|let me know|comment below|"
                     r"follow (me|for)|repost|share (this|if)|drop a|tag someone|dm me|link in (the )?comments|"
                     r"remember:|\?\s*$)")


def paragraphs(t):
    return [p.strip() for p in re.split(r"\n+", t) if p.strip()]


def fake_suspense(t):
    ps = paragraphs(t)
    short = [p for p in ps if len(p.split()) <= 6]
    staccato = len(ps) >= 5 and len(short) / len(ps) >= 0.5
    return not (staccato or "..." in t or "…" in t)


def read_next_bait(t):
    return not READ_NEXT.search(t)


def cliche_hook(t):
    first = paragraphs(t)[0] if paragraphs(t) else ""
    return not CLICHE_HOOK.search(first)


def empty_intensifiers(t):
    words = max(len(t.split()), 1)
    hits = len(INTENSIFIERS.findall(t))
    return hits == 0 or (hits == 1 and words > 120)


def guru_ending(t):
    ps = paragraphs(t)
    tail = " ".join(ps[-1:]) if ps else ""
    return not CTA_END.search(tail)


def formatting_slop(t):
    emojis = len(EMOJI.findall(t))
    hashtags = len(re.findall(r"(?<!\w)#\w+", t))
    arrows = len(re.findall(r"->|→|👉|➡", t))
    caps = len([w for w in re.findall(r"\b[A-Z]{4,}\b", t) if w not in {"HTTP", "JSON", "HTML", "AWS", "SAAS", "LLMS"}])
    bullets = len(re.findall(r"(?m)^\s*(\d+[.)]|[-•✅✔️🔹▪])\s", t))
    return emojis <= 1 and hashtags == 0 and arrows == 0 and caps <= 1 and bullets < 5


HEURISTICS = {
    "fake_suspense": fake_suspense,
    "read_next_bait": read_next_bait,
    "cliche_hook": cliche_hook,
    "empty_intensifiers": empty_intensifiers,
    "guru_ending": guru_ending,
    "formatting_slop": formatting_slop,
}
