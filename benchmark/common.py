"""Shared helpers: run `claude -p` with structured output, JSONL I/O, a resumable thread pool."""
import json
import os
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
SKILL = os.path.join(os.path.dirname(ROOT), "skills", "eddie", "SKILL.md")

CLASSIFIERS = [
    ("fake_suspense", "Fake suspense"),
    ("exaggerated_claims", "Exaggerated claims / fake certainty"),
    ("read_next_bait", "Read-the-next-line bait"),
    ("abstract_claims", "Abstract claims without support"),
    ("repetitive_lessons", "Repetitive lessons / restated points"),
    ("vagueness", "Vague, non-specific content"),
    ("cliche_hook", "Cliché / overpromising hook"),
    ("empty_intensifiers", "Empty intensifiers & buzzwords"),
    ("guru_ending", "Guru ending / moral / CTA bait"),
    ("formatting_slop", "Formatting slop (emoji, arrows, hashtags, caps, forced lists)"),
]

_lock = threading.Lock()


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def append_jsonl(path, obj):
    with _lock, open(path, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def claude(prompt, schema, model, system_prompt=None, system_prompt_file=None, timeout=600):
    """One non-interactive Claude call with no tools/MCP/settings; returns (structured_output, cost)."""
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--setting-sources", "", "--output-format", "json",
           "--json-schema", json.dumps(schema)]
    if system_prompt_file:
        cmd += ["--system-prompt-file", system_prompt_file]
    elif system_prompt:
        cmd += ["--system-prompt", system_prompt]
    cmd.append(prompt)
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    j = json.loads(p.stdout)
    if j.get("is_error") or j.get("structured_output") is None:
        raise RuntimeError(f"claude error: {str(j.get('result'))[:300]}")
    return j["structured_output"], j.get("total_cost_usd", 0.0)


def run_pool(jobs, fn, workers, retries=2):
    """jobs: list of (key, payload). fn(payload) -> None (writes its own output). Retries failures."""
    failed = []
    total_cost = 0.0

    def attempt(key, payload):
        last = None
        for _ in range(retries + 1):
            try:
                return fn(payload)
            except Exception as e:  # noqa: BLE001
                last = e
        raise last

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(attempt, k, p): k for k, p in jobs}
        for i, fut in enumerate(as_completed(futs), 1):
            k = futs[fut]
            try:
                total_cost += fut.result() or 0.0
            except Exception as e:  # noqa: BLE001
                failed.append((k, str(e)[:200]))
            if i % 10 == 0 or i == len(futs):
                print(f"  {i}/{len(futs)} done, failed={len(failed)}, cost=${total_cost:.2f}", flush=True)
    for k, e in failed:
        print("FAILED", k, e)
    return failed
