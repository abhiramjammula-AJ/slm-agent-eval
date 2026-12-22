"""Summarise result files and flag regressions against a saved baseline."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


def load(path: str | Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def summarise(rows: list[dict]) -> dict[tuple[str, str], dict]:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        model = r["model"] if r.get("prompt", "base") == "base" else f'{r["model"]} ({r["prompt"]})'
        groups[(model, r["mode"])].append(r)
    out = {}
    for key, rs in sorted(groups.items()):
        n = len(rs)
        out[key] = {
            "tasks": n,
            "visible_pass_rate": sum(r.get("visible_passed", r["hidden_passed"]) for r in rs) / n,
            "pass_rate": sum(r["hidden_passed"] for r in rs) / n,
            "kept_name_rate": sum(r.get("kept_name", True) for r in rs) / n,
            "strict_pass_rate": sum(r["hidden_passed"] and r.get("kept_name", True) for r in rs) / n,
            "mean_attempts": sum(r["attempts"] for r in rs) / n,
            "mean_seconds": sum(r["seconds"] for r in rs) / n,
        }
    return out


def to_markdown(summary: dict[tuple[str, str], dict]) -> str:
    lines = ["| Model | Mode | Tasks | Looks correct (visible tests) | Correct (hidden tests) | Kept function name | Correct and kept name "
             "| Mean attempts | Mean seconds |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (model, mode), s in summary.items():
        lines.append(f"| {model} | {mode} | {s['tasks']} | {s['visible_pass_rate']:.0%} | {s['pass_rate']:.0%} | "
                     f"{s['kept_name_rate']:.0%} | {s['strict_pass_rate']:.0%} | "
                     f"{s['mean_attempts']:.2f} | {s['mean_seconds']:.1f} |")
    return "\n".join(lines)


def regressions(baseline: list[dict], current: list[dict]) -> list[str]:
    """Tasks that passed in the baseline run but fail now, per model and mode."""
    before = {(r["model"], r["mode"], r["task_id"]) for r in baseline if r["hidden_passed"]}
    return sorted(f"{m}/{mode}/{t}" for (m, mode, t) in before
                  if not any(r["hidden_passed"] for r in current
                             if (r["model"], r["mode"], r["task_id"]) == (m, mode, t)))


if __name__ == "__main__":
    # python -m slmeval.report results/*.jsonl  -> one combined table
    import sys
    rows = [r for path in sys.argv[1:] if not path.endswith("_details.jsonl") for r in load(path)]
    print(to_markdown(summarise(rows)))
