"""Rewrite every corpus post with the eddie skill (SKILL.md as the system prompt). Resumable."""
import os
import sys

from common import OUT, SKILL, append_jsonl, claude, read_jsonl, run_pool

MODEL = os.environ.get("REWRITE_MODEL", "sonnet")
SCHEMA = {
    "type": "object",
    "properties": {
        "rewrite": {"type": "string", "description": "The rewritten post, ready to copy."},
        "missing_detail_question": {"type": "string", "description": "Optional single question; empty if none."},
    },
    "required": ["rewrite"],
}
PROMPT = """Rewrite this LinkedIn draft. Return only the rewrite (plus one missing-detail question if a real detail would materially improve it).

<draft>
{text}
</draft>"""

out_path = os.path.join(OUT, "rewrites.jsonl")


def work(post):
    res, cost = claude(PROMPT.format(text=post["text"]), SCHEMA, MODEL, system_prompt_file=SKILL)
    append_jsonl(out_path, {"id": post["id"], "rewrite": res["rewrite"].strip(),
                            "question": (res.get("missing_detail_question") or "").strip(), "model": MODEL})
    return cost


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    corpus = read_jsonl(os.path.join(OUT, "corpus.jsonl"))[:limit]
    done = {r["id"] for r in read_jsonl(out_path)}
    jobs = [(p["id"], p) for p in corpus if p["id"] not in done]
    print(f"rewriting {len(jobs)} posts with {MODEL}")
    run_pool(jobs, work, workers=8)
