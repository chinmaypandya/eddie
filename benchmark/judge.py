"""Blind LLM judge: scores originals and rewrites (shuffled together) on the 10 slop classifiers.

Each text is labelled only by an opaque key; the judge never sees which version it is,
and a post's original and rewrite never share a batch. Resumable.
"""
import json
import os
import random

from common import CLASSIFIERS, OUT, append_jsonl, claude, read_jsonl, run_pool

MODEL = os.environ.get("JUDGE_MODEL", "opus")
BATCH = 5

RUBRIC = """You are a strict, consistent annotator of LinkedIn posts. For each post, decide for each of 10
classifiers whether the post PASSES (does NOT exhibit the problem) or FAILS (clearly exhibits it).
Judge each post on its own. Do not reward or penalise length itself. If a problem is only trace-level
and is doing real work (e.g. one natural emoji, an honest list of genuinely distinct items), PASS.

1. fake_suspense: manufactures suspense instead of informing: staccato one-line paragraphs building to a
   reveal, ellipses, withheld information, dramatic pauses ("And then it happened.", "Everything changed.").
   Line breaks used only to make the post easy to scan are fine.
2. exaggerated_claims: hyperbole, inflated stakes or fake certainty; a personal observation stated as a
   universal law ("I'm BLOWN away", "changed my life forever", "the only skill that matters", "nobody does X").
3. read_next_bait: sentences whose main job is to push the reader to the next line or to announce what the
   next sentence will say ("Here's why:", "Here's the thing.", "Let me explain.", "The result?",
   "Guess what?", "But here's the twist", "Read that again.", "Let that sink in.").
4. abstract_claims: abstract claims or advice ("Consistency beats talent", "Clarity is kindness") that are
   not grounded in a concrete example, event, number, decision or observation in the post itself.
5. repetitive_lessons: says the same point or lesson more than once in different words; summary lines that
   restate the post; list items that are the same idea reworded.
6. vagueness: relies on vague subjects and generic statements ("success", "growth", "the journey",
   "mindset", "people these days") where a specific detail is needed; could have been written by almost anyone.
7. cliche_hook: the opening line is a formulaic or overpromising hook ("In today's fast-paced world",
   "Nobody talks about", "Unpopular opinion:", "Stop doing X", "I was today years old", a shock claim)
   or promises more than the body delivers.
8. empty_intensifiers: empty intensifiers, hype words or buzzwords doing no work ("game-changing",
   "incredible", "transformative", "powerful", "truly", "deeply", "SUPER", "leverage", "synergy", "unlock").
9. guru_ending: ends on a tidy moral, maxim, slogan, rhetorical question, engagement bait or CTA
   ("Agree?", "What do you think?", "Follow for more", "Repost if...", "Remember: ...") that is not a
   natural part of the content. An ending that simply stops, or that gives the concrete link/details the
   post exists to share, PASSES.
10. formatting_slop: decorative emojis or emoji bullets, arrows (-> / 👉), hashtags, ALL-CAPS emphasis,
   or a forced numbered/bulleted list whose items are not genuinely distinct.

For every FAIL give a short verbatim quote (max 12 words) as evidence; for a PASS leave evidence empty."""

item_props = {"key": {"type": "string"}}
for cid, _ in CLASSIFIERS:
    item_props[cid] = {"type": "object",
                       "properties": {"pass": {"type": "boolean"}, "evidence": {"type": "string"}},
                       "required": ["pass", "evidence"]}
SCHEMA = {"type": "object",
          "properties": {"results": {"type": "array", "items": {"type": "object", "properties": item_props,
                                                                 "required": list(item_props)}}},
          "required": ["results"]}

out_path = os.path.join(OUT, "judgements.jsonl")


def make_batches(units, seed=7):
    """Shuffle units; greedily fill batches so no batch holds both versions of one post."""
    rng = random.Random(seed)
    units = units[:]
    rng.shuffle(units)
    batches = []
    for u in units:
        for b in batches:
            if len(b) < BATCH and all(x["post_id"] != u["post_id"] for x in b):
                b.append(u)
                break
        else:
            batches.append([u])
    return batches


def work(batch):
    keyed = {f"T{i + 1}": u for i, u in enumerate(batch)}
    body = "\n\n".join(f"<post key=\"{k}\">\n{u['text']}\n</post>" for k, u in keyed.items())
    res, cost = claude(f"Annotate each of these {len(keyed)} posts. Return one result per key.\n\n{body}",
                       SCHEMA, MODEL, system_prompt=RUBRIC)
    got = {r["key"]: r for r in res["results"]}
    if set(got) != set(keyed):
        raise RuntimeError(f"keys mismatch: {sorted(got)} vs {sorted(keyed)}")
    for k, u in keyed.items():
        r = got[k]
        append_jsonl(out_path, {"post_id": u["post_id"], "version": u["version"], "model": MODEL,
                                **{cid: r[cid] for cid, _ in CLASSIFIERS}})
    return cost


if __name__ == "__main__":
    corpus = {p["id"]: p for p in read_jsonl(os.path.join(OUT, "corpus.jsonl"))}
    rewrites = {r["id"]: r for r in read_jsonl(os.path.join(OUT, "rewrites.jsonl"))}
    done = {(j["post_id"], j["version"]) for j in read_jsonl(out_path)}
    units = []
    for pid in rewrites:  # only judge posts that have a rewrite, so the comparison is paired
        units.append({"post_id": pid, "version": "original", "text": corpus[pid]["text"]})
        units.append({"post_id": pid, "version": "rewrite", "text": rewrites[pid]["rewrite"]})
    units = [u for u in units if (u["post_id"], u["version"]) not in done]
    batches = make_batches(units)
    print(f"judging {len(units)} texts in {len(batches)} batches with {MODEL}")
    run_pool([(str(i), b) for i, b in enumerate(batches)], work, workers=6)
