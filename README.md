# Small-LLM Agent Evaluation Harness

Does an agent loop actually help small open language models write correct code, or does it just let them pass the checks they were shown?

This harness runs small open models (0.5B to 2B parameters, on a laptop) on JavaScript-to-Python translation tasks in two modes:

- **direct**: one attempt, no feedback (the baseline)
- **agent**: write code, call a `run_visible_tests` tool, read the error, retry (up to 3 attempts)

Every task has **visible tests**, which the agent can use, and **hidden tests**, which only the scorer sees. The score is the hidden-test pass rate, so an agent that overfits to the visible tests gets no credit.

> **Status: work in progress (Dec 2026).** Results below will be filled in from real runs.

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

| Model | Mode | Tasks | Hidden-test pass rate | Mean attempts | Mean seconds |
| --- | --- | --- | --- | --- | --- |
| _to fill_ | | | | | |

## Build plan (Dec 2026)

| Day | Goal |
| --- | --- |
| 1 | Set up locally, run Qwen2.5-Coder-0.5B-Instruct in both modes, read every failure |
| 2 | Add Qwen2.5-Coder-1.5B-Instruct and SmolLM2-1.7B-Instruct; add 10+ harder tasks (dates, classes, string formatting) |
| 3 | Full run; fill the results table; write what the agent loop fixes and what it can't |
| 4 | Regression demo: change the system prompt, re-run with `--baseline`; record peak memory |
| 5 | Polish README, make the repo public |
