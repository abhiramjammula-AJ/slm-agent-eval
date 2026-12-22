# Small-LLM Agent Evaluation Harness

Does an agent loop actually help small open language models write correct code, or does it just let them pass the checks they were shown?

This harness runs small open models (0.5B to 2B parameters, on a laptop) on JavaScript-to-Python translation tasks in two modes:

- **direct**: one attempt, no feedback (the baseline)
- **agent**: write code, call a `run_visible_tests` tool, read the error, retry (up to 3 attempts)

Every task has **visible tests**, which the agent can use, and **hidden tests**, which only the scorer sees. The score is the hidden-test pass rate, so an agent that overfits to the visible tests gets no credit.

## How it works

```
tasks/*.jsonl ──► model (Hugging Face, local) ──► extract code block
                        ▲                               │
                        └── tool error (agent mode) ◄── run visible tests (subprocess, timeout)
                                                        │
                                          hidden tests ─► pass / fail, attempts, seconds
                                                        │
                                   results/<model>.jsonl ─► summary table + regression check
```

There are 27 tasks, each chosen to hit a real translation trap: JavaScript `%` keeps the sign of the left operand, `Math.round(2.5)` is 3 but Python's `round(2.5)` is 2, default `sort()` compares numbers as strings, `[]` and `{}` are truthy, `split(",", 2)` drops the rest, `replace` changes only the first match, `x | 0` wraps to 32 bits.

### Two scores, not one

The first run showed Qwen2.5-Coder-0.5B renaming almost every function to Python style (`countVowels` became `count_vowels`) even when told to keep the name. Under strict scoring that hid whether the code itself was right. So the harness now reports two things separately:

- **Correct**: the hidden tests pass, with the snake_case name accepted as an alias
- **Kept function name**: the model followed the instruction to keep the exact name

## Run it

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q                                            # no model download needed
PYTHONPATH=src python -m slmeval.run --model Qwen/Qwen2.5-Coder-0.5B-Instruct
PYTHONPATH=src python -m slmeval.run --model Qwen/Qwen2.5-Coder-0.5B-Instruct \
    --baseline results/old_run.jsonl                 # exits 1 if any task regressed
PYTHONPATH=src python -m slmeval.run --backend ollama --model qwen2.5-coder:1.5b-instruct --prompt js-aware \
    --baseline results/ollama-qwen2.5-coder-1.5b-instruct.jsonl   # prompt experiment + regressions
python -m slmeval.report results/Qwen2.5-Coder-0.5B-Instruct.jsonl results/SmolLM2-1.7B-Instruct.jsonl   # one combined table
```

### Without PyTorch (Ollama)

If PyTorch won't load (for example, Windows Smart App Control blocks its DLLs), install [Ollama](https://ollama.com) and run quantised builds instead:

```bash
ollama pull qwen2.5-coder:0.5b
PYTHONPATH=src python -m slmeval.run --backend ollama --model qwen2.5-coder:0.5b
```

Ollama models are 4-bit quantised, so compare them with each other, not with full-precision Hugging Face runs.

Model-written code runs in a separate process with a timeout. That stops crashes and infinite loops but is **not** a security sandbox, so only run it on your own machine.

## Results

Run on 21 Dec 2026, on a Windows laptop CPU, through Ollama (4-bit quantised builds), greedy decoding, 27 tasks, up to 3 agent attempts.

| Model | Mode | Looks correct (visible tests) | Correct (hidden tests) | Kept function name | Mean attempts | Mean seconds |
| --- | --- | --- | --- | --- | --- | --- |
| qwen2.5-coder 0.5B | direct | 67% | 26% | 74% | 1.00 | 3.2 |
| qwen2.5-coder 0.5B | agent | 67% | 30% | 78% | 1.67 | 5.2 |
| qwen2.5-coder 1.5B | direct | 78% | 33% | 48% | 1.00 | 3.9 |
| qwen2.5-coder 1.5B | agent | 81% | 33% | 48% | 1.41 | 5.4 |
| SmolLM2 1.7B | direct | 70% | 26% | 70% | 1.00 | 6.4 |
| SmolLM2 1.7B | agent | 81% | 33% | 70% | 1.48 | 8.6 |

### What this shows

1. **Visible tests overstate correctness by more than 2x.** Every model passed 67-81% of the checks it could see, but only 26-33% of the hidden ones. Most failures are JavaScript behaviours copied into Python calls that look the same and act differently (`split` with a regex string, `int()` vs `Math.floor`, `%` with negatives, `round(2.5)`).
2. **The agent loop mostly optimises for what it can see.** For SmolLM2 it raised the visible pass rate by 11 points and real correctness by 7 (2 tasks). For Qwen 1.5B it added nothing real. When the visible test passes, the agent stops, sure it is done.
3. **A bigger model was not more correct.** Qwen 1.5B looked better on visible tests than 0.5B but matched it on hidden tests, and kept the requested function name far less often (48% vs 74-78%).

### Day 4 experiment: tell the model about the traps

`--prompt js-aware` adds a list of JavaScript-vs-Python differences to the system prompt. `--baseline` then lists every task that passed with the base prompt but fails with the new one, because a prompt that helps on average can still break tasks that used to work.

The hints name the same traps the tasks test, so this is a best case, not a fair measure of general skill: if even this barely helps, prompting is not the fix.

Run on 22 Dec 2026, same setup as above, Qwen2.5-Coder only.

| Model | Mode | Correct, base prompt | Correct, js-aware prompt | Kept name, base | Kept name, js-aware | Regressions |
| --- | --- | --- | --- | --- | --- | --- |
| qwen2.5-coder 0.5B | direct | 26% | 26% | 74% | 70% | reverse_words |
| qwen2.5-coder 0.5B | agent | 30% | 26% | 78% | 70% | reverse_words, dedupe_keep_order |
| qwen2.5-coder 1.5B | direct | 33% | 26% | 48% | 44% | days_between, dedupe_keep_order |
| qwen2.5-coder 1.5B | agent | 33% | 30% | 48% | 44% | days_between |

**Telling the model about the traps did not help, and it broke tasks that used to pass.** Even with the hints naming the exact traps, correctness stayed the same or fell, and 3 previously passing results per model failed (caught by `--baseline`). The models also kept the function name less often, although the new prompt asked for it explicitly. At this size the limit seems to be the model, not the instructions: longer prompts add text the model has to handle without giving it the ability to act on it.

**Limits:** 27 tasks means one task is 3.7 points, so differences under about 4 tasks are noise. The models are 4-bit quantised, so full-precision results may differ. One run each, greedy decoding.

## Build plan (Dec 2026)

| Day | Goal |
| --- | --- |
| 1 | Set up locally, run Qwen2.5-Coder-0.5B-Instruct in both modes, read every failure |
| 2 | Add Qwen2.5-Coder-1.5B-Instruct and SmolLM2-1.7B-Instruct; add 10+ harder tasks (dates, classes, string formatting) |
| 3 | Full run; fill the results table; write what the agent loop fixes and what it can't |
| 4 | Regression demo: change the system prompt, re-run with `--baseline`; record peak memory |
| 5 | Polish README, make the repo public |
