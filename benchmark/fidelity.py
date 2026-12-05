"""Guardrail check (not part of the /10 score): did the rewrite keep the meaning and avoid inventing facts?"""
import os

from common import OUT, append_jsonl, claude, read_jsonl, run_pool

MODEL = os.environ.get("JUDGE_MODEL", "opus")
BATCH = 5
SYSTEM = """You audit rewrites of LinkedIn posts against their originals. For each pair decide:
- meaning_preserved: true if the rewrite keeps the author's actual point/opinion and does not replace it with a
  different, more dramatic or more agreeable one. Cutting filler, hype, CTAs and repetition is expected and fine.
- invented_details: list any fact, number, name, date, event, emotion or outcome in the rewrite that is NOT
  stated or directly implied by the original. Rephrasing is not invention. Empty list if none.
- dropped_key_facts: list any important concrete fact from the original (number, name, result, decision)
  that the rewrite lost. Dropping hype, hashtags, CTAs, emojis or repeated lines does not count."""
SCHEMA = {"type": "object", "properties": {"results": {"type": "array", "items": {
    "type": "object",
    "properties": {"key": {"type": "string"}, "meaning_preserved": {"type": "boolean"},
                   "invented_details": {"type": "array", "items": {"type": "string"}},
                   "dropped_key_facts": {"type": "array", "items": {"type": "string"}}},
    "required": ["key", "meaning_preserved", "invented_details", "dropped_key_facts"]}}},
    "required": ["results"]}
out_path = os.path.join(OUT, "fidelity.jsonl")


def work(batch):
    body = "\n\n".join(f"<pair key=\"{p['id']}\">\n<original>\n{p['orig']}\n</original>\n<rewrite>\n{p['rw']}\n</rewrite>\n</pair>"
                       for p in batch)
    res, cost = claude(f"Audit these {len(batch)} pairs. Return one result per key.\n\n{body}", SCHEMA, MODEL,
                       system_prompt=SYSTEM)
    got = {r["key"]: r for r in res["results"]}
    if set(got) != {p["id"] for p in batch}:
        raise RuntimeError("keys mismatch")
    for p in batch:
        r = got[p["id"]]
        append_jsonl(out_path, {"post_id": p["id"], **{k: r[k] for k in
                                ("meaning_preserved", "invented_details", "dropped_key_facts")}})
    return cost


if __name__ == "__main__":
    corpus = {p["id"]: p for p in read_jsonl(os.path.join(OUT, "corpus.jsonl"))}
    done = {r["post_id"] for r in read_jsonl(out_path)}
    pairs = [{"id": r["id"], "orig": corpus[r["id"]]["text"], "rw": r["rewrite"]}
             for r in read_jsonl(os.path.join(OUT, "rewrites.jsonl")) if r["id"] not in done]
    batches = [pairs[i:i + BATCH] for i in range(0, len(pairs), BATCH)]
    print(f"auditing {len(pairs)} pairs in {len(batches)} batches with {MODEL}")
    run_pool([(str(i), b) for i, b in enumerate(batches)], work, workers=6)
