# Benchmarks

[Notebook 02](course/02_jev_vs_llm.ipynb) asks the **same typed questions** about the **same labeled data**
to three contestants, and reports everything, including where Jev lost.

![Jev vs a small and a frontier LLM](assets/jev-vs-llm.png)

## Setup

| Contestant | How it answers |
|---|---|
| **Jev** (`typesafe/jev-1.13-20260917`) | the System One API, through OpenRouter |
| **Small LLM** (`openai/gpt-6-luna`) | the *same* typed question, through [`system-one-adapter`](https://github.com/typesafe-ai/system-one-adapter-python) |
| **Frontier LLM** (`openai/gpt-6-sol`) | the same, with a big model |

The adapter makes the LLMs answer the exact same `Noul` / `Choice` questions and return probabilities, so
this is a like-for-like comparison, not a prompt-writing contest. Every contestant ran with 4 parallel
workers.

| Task | Data | Question |
|---|---|---|
| **A: SMS scam** (easy) | 40 texts, 20 scams | `Noul`: is this a scam? |
| **B: email category** (harder) | 40 emails, 8 categories | `Choice`: which of 8 categories? |

## Results (run of 2026-09-23)

| Contestant | A: accuracy | A: Brier ↓ | B: accuracy | p50 latency | p95 latency | $ per 1,000 decisions |
|---|---|---|---|---|---|---|
| **Jev** | 98% | 0.029 | **92%** | **409 ms** | **686 ms** | **$0.019** |
| Small LLM | 98% | 0.008 | 90% | 2,427 ms | 3,848 ms | $0.082 |
| Frontier LLM | 100% | 0.000 | 92% | 2,901 ms | 4,271 ms | $1.667 |

**Jev vs the small LLM:** 5.9x faster, 4.3x cheaper. **Jev vs the frontier LLM:** 7.1x faster, 88x cheaper.

Numbers move a little between runs: an earlier run the same day gave 6.8x / 8.1x faster and 87x cheaper. The ratios, not the exact milliseconds, are the stable result.

## How to read this honestly

- **The easy task saturates.** Every model gets about 100% on obvious scam texts, so task A mostly tells
  you about speed and cost.
- **The LLMs had better Brier scores on task A.** They were confident *and* right on an easy set. Jev put
  some legitimate-but-scammy-looking texts (a bill that's due, a sale ending tonight) in the 0.1-0.5 range.
  It didn't block them, but it was less certain.
- **On the harder task, Jev matched the frontier model** (92%) and beat the small one (90%).
- **Speed and cost are Jev's clearest advantage.** It was 6-7x faster at the median and 4-88x cheaper per
  decision, and its latency was more consistent (p95).
- **Structural advantages don't show up in a table:** Jev's answer is *always* one of your options (no
  parsing, no retries), and one call answers many questions at once.

## Per-class results (task B)

Precision, recall and F1 for each email category. There are **only 5 emails per class**, so one mistake
moves a class's recall by 0.2: read this as a map of *where* errors happen, not as a per-class benchmark.

| Class | Jev P / R / F1 | Small LLM P / R / F1 | Frontier LLM P / R / F1 |
|---|---|---|---|
| action_request | 0.83 / 1.00 / 0.91 | 0.83 / 1.00 / 0.91 | 0.83 / 1.00 / 0.91 |
| meeting | 1.00 / 0.80 / 0.89 | 1.00 / 0.60 / 0.75 | 1.00 / 0.80 / 0.89 |
| billing | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| newsletter | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| security_alert | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| phishing | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| personal | 1.00 / 0.60 / 0.75 | 1.00 / 0.60 / 0.75 | 1.00 / 0.60 / 0.75 |
| notification | 0.71 / 1.00 / 0.83 | 0.62 / 1.00 / 0.77 | 0.71 / 1.00 / 0.83 |
| **macro F1** | **0.92** | **0.90** | **0.92** |

All three models struggled with the same boundary: **personal vs action_request / notification**. Jev's three
misses were "Can you drive on Saturday?" (a friend's request, labeled personal, read as an action request),
"Water shut-off tomorrow 9-12" (labeled personal, read as a notification) and "Meeting recording available"
(labeled meeting, read as a notification). These are arguably labeling ambiguities as much as model errors.
Tightening the category descriptions is the fix.

## Known limits, tested live

Notebook 02 also tries three of Jev's documented weak spots: counting, date comparison and adversarial text.
Jev got these particular examples right, but TypeSafe's own docs say not to rely on it for them, so the
course does them in code. See [When not to use Jev](learn/when-not-to-use-jev.md).

## Jev versions: 1.13 vs 1.14 vs 1.16

TypeSafe released **Jev 1.16** on December 16, 2026. It's their first long-term-support model, supported
through at least December 16, 2028. TypeSafe expects it to be "a strict improvement for almost all use
cases" but didn't publish benchmarks, so this section measures it with the same questions and the same
labeled data as the table above. (The run above used `jev-1.13-20260917`.)

[`scripts/bench_jev_versions.py`](https://github.com/harshithsunku/learn-jev-end-to-end/blob/main/scripts/bench_jev_versions.py)
asks every version tasks A and B, repeats the run to steady the latency numbers, and also counts **how many
answers the newer version changed**, and whether each change fixed or broke a labeled answer. That last column
is the one to read before you upgrade a production job: a model can keep the same accuracy and still
change which items it gets wrong.

<!-- jev-versions:start -->
Run of 2026-12-23, 2 repeats per version, 4 parallel workers. Accuracy and Brier are averaged over the repeats; latency covers every call; changed answers compare the first repeat.

![Jev versions side by side](assets/jev-versions.png)

| Version | Answered by | A: accuracy | A: Brier ↓ | B: accuracy | p50 latency | p95 latency | $ per 1,000 decisions | Answers changed vs jev-1.13 |
|---|---|---|---|---|---|---|---|---|
| **jev-1.13** | `typesafe/jev-1.13-20260917` | 98% | 0.029 | 92% | 114 ms | 174 ms | $0.0188 | baseline |
| **jev-1.14** | `typesafe/jev-1.14-20261014` | 100% | 0.016 | 92% | 110 ms | 160 ms | $0.0188 | 1 (1 fixed, 0 broke) |
| **jev-1.16** | `typesafe/jev-1.16-20261216` | 100% | 0.007 | 92% | 123 ms | 171 ms | $0.0094 | 1 (1 fixed, 0 broke) |

Total cost of this run: $0.0075.
<!-- jev-versions:end -->

**How to read it:**

- **Jev 1.16 is a safe upgrade on this data.** It changed one answer out of 80, a fix, and broke none. Task B
  didn't move at all: 1.14 and 1.16 picked the same category as 1.13 for all 40 emails, at 92% accuracy.
- **The one change is the one you'd want.** Text `s040` is a genuine bank one-time-passcode message. Jev 1.13
  put it at P(scam) = 0.52, just over the line, 1.14 at 0.26, and 1.16 at 0.13.
- **Calibration got better.** The task A Brier score fell from 0.029 to 0.016 to 0.007. Version 1.16 is more
  confident *and* right, which closes most of the gap to the LLMs in the table at the top.
- **Speed didn't change.** All three are within about 10 ms at the median. These calls ran from a GitHub
  Actions runner, which is why they're faster than the September run above: compare versions within a run,
  not across runs.
- **1.16 costs half as much for now.** That's TypeSafe's 50% launch discount, which runs to December 31, 2026.
  At list price all three cost the same.

```bash
uv run python scripts/bench_jev_versions.py --dry-run   # the plan and a cost estimate, no calls
uv run python scripts/bench_jev_versions.py             # about 480 Jev calls, around a cent
```

The course's default model, `~typesafe/jev-latest`, follows the newest version. The *Answered by* column
shows the exact snapshot that answered each call. To compare other versions, pass their ids, oldest first:
`--models typesafe/jev-1.13,typesafe/jev-1.16`.

## Run it yourself

```bash
uv run jupyter nbconvert --to notebook --execute --inplace 02_jev_vs_llm.ipynb
```

It takes about 2 minutes and costs about $0.14, mostly the frontier model. Change `MODEL` and
`SMART_MODEL` in `.env` to benchmark other LLMs. Your numbers will differ from ours: that's the point of
running it.
