"""CLI: python -m slmeval.run --model Qwen/Qwen2.5-Coder-0.5B-Instruct --mode direct agent"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agent import solve
from .models import HFModel, OllamaModel
from .report import load, regressions, summarise, to_markdown


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True,
                   help="Hugging Face id (e.g. Qwen/Qwen2.5-Coder-0.5B-Instruct) or Ollama tag (e.g. qwen2.5-coder:0.5b)")
    p.add_argument("--backend", choices=["hf", "ollama"], default="hf")
    p.add_argument("--mode", nargs="+", default=["direct", "agent"], choices=["direct", "agent"])
    p.add_argument("--tasks", default="tasks/js_to_python.jsonl")
    p.add_argument("--prompt", choices=["base", "js-aware"], default="base",
                   help="system prompt variant (results file gets a suffix for non-base prompts)")
    p.add_argument("--max-attempts", type=int, default=3)
    p.add_argument("--out", default="results")
    p.add_argument("--baseline", help="earlier results .jsonl to check for regressions")
    args = p.parse_args(argv)

    tasks = load(args.tasks)
    model = OllamaModel(args.model) if args.backend == "ollama" else HFModel(args.model)
    stem = model.name if args.prompt == "base" else f"{model.name}__{args.prompt}"
    out_path = Path(args.out) / f"{stem}.jsonl"
    details_path = Path(args.out) / f"{stem}_details.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows, details = [], []
    for mode in args.mode:
        for task in tasks:
            o = solve(model, task, mode, args.max_attempts, args.prompt)
            rows.append({"model": model.name, "prompt": args.prompt, "mode": mode, "task_id": o.task_id,
                         "hidden_passed": o.hidden_passed, "kept_name": o.kept_name,
                         "visible_passed": o.attempts[-1].visible_passed,
                         "attempts": o.n_attempts,
                         "seconds": round(o.seconds, 2)})
            print(f"{mode:6} {o.task_id:24} {'PASS' if o.hidden_passed else 'fail'} "
                  f"({o.n_attempts} tries, {o.seconds:.1f}s)"
                  f"{'' if o.kept_name else '  [renamed function]'}", flush=True)
            last = o.attempts[-1]
            if not o.hidden_passed:
                why = last.error.splitlines()[-1] if last.error else "visible tests passed, hidden tests failed"
                print(f"         -> {why}", flush=True)
            details.append({"model": model.name, "mode": mode, "task_id": o.task_id,
                            "hidden_passed": o.hidden_passed,
                            "attempts": [vars(a) for a in o.attempts]})
    out_path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    details_path.write_text("".join(json.dumps(d) + "\n" for d in details))
    print(f"\nSaved {out_path} and every attempt's code and error in {details_path}")
    print("\n" + to_markdown(summarise(rows)))

    if args.baseline:
        regs = regressions(load(args.baseline), rows)
        print(f"\nRegressions vs {args.baseline}: {len(regs)}")
        for r in regs:
            print("  " + r)
        return 1 if regs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
