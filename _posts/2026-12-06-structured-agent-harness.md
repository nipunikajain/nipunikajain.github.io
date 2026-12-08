---
title: "Does a structured agent harness beat a single-session loop?"
short_title: "Structured harness against a single-session loop"
subtitle: "Three equal-budget experiments, from ten small functions to a 30-feature SQL engine, testing a pattern that was published without numbers."
description: "Three controlled experiments on a one-feature-per-session agent harness. It never passed more features than a simple loop, and passed far fewer under a tight budget. The long-horizon regime it targets was not reached."
date: 2026-12-06
experiment_date: 2026-06-15
kind: experiment
track: agents
tags: [agent-harness, long-running-agents, token-budget, negative-result]
repo: https://github.com/nipunikajain/agent-harness-experiments/tree/master/experiments
spend: "$13.16"
image: /assets/og/harness.png
question: "With model, tools, task and token budget held fixed, does a one-feature-per-session harness complete more graded features than a single-session loop?"
finding: "No, on the three tasks tested. The structured harness matched the simple loop on an easy task, passed 7.7 of 20 features where the loop passed all 20 under a tight budget, and scored a lower mean on a 30-feature SQL engine."
scope: "Tasks of 10 to 30 features, two to four seeds per arm. The harness is designed for much longer horizons, which these experiments did not reach."
---

## Motivation

Anthropic's engineering article on harnesses for long-running agents describes a pattern for multi-hour coding work: an initializer sets up a feature list, then a coding agent works on one feature per session and leaves clean, documented state for the next session.[^an] The article is qualitative. It reports no benchmark and no success rate, and its example is an application with over 200 features built with a frontier model.

The pattern costs tokens, because every session re-reads state and re-verifies. I wanted to know at what task size that overhead starts paying for itself, on a budget I could afford.

## Hypothesis

The article makes no quantitative claim, so I wrote one to test. This operationalization is mine.

> Holding model, tools, task and total token budget fixed, a structured harness completes more objectively graded features than a single-session loop.

The proposed mechanism is that clean state per session keeps per-turn context small, so more useful work fits in a fixed budget.

## Experimental design

**Arms.** One config field changes, `harness.strategy`.

- *Single-session loop.* The agent gets the whole feature list in one session. The transcript grows every turn.
- *Structured harness.* One feature per session. Context is reset each session to a compact documented state: the feature list, a progress log and the current code.

**Controls.** Same model, same four tools (`write_file`, `read_file`, `list_files`, `run_tests`) and the same hard per-run token cap in both arms. The equal cap removes the explanation that the structured arm simply had more compute.

**Grading.** Deterministic checks per feature. For the SQL engine, each feature's query battery runs against the agent's engine and a reference engine, and passes only if the results match. I validated the graders first: an empty workspace scores zero, a reference solution scores full marks and a single injected bug is caught.

**Seeds.** Each seed is an independent stochastic run at temperature 1.0. Agent runs are not bit-reproducible, so a seed is a sample and not a replay.

| Experiment | Task | Model | Seeds per arm | Token cap per run |
| --- | --- | --- | ---: | ---: |
| 1 | 10 independent Python functions | Claude Sonnet 4.6 | 3 | 120,000 |
| 2 | 20 independent Python functions | Claude Haiku 4.5 | 3 | 80,000 |
| 3a | Mini SQL engine, 30 interacting features | Claude Haiku 4.5 | 4 | 500,000 |
| 3b | Mini SQL engine, 30 interacting features | Claude Sonnet 4.6 | 2 | 500,000 |

Experiment 2 used a weaker model, more features and a tighter cap to make it harder for a single session to finish. Experiment 3 moved to a task that cannot be written in one pass: a roughly 500-line engine where one parser bug can break many features.

## Results

### Quality

{% include paired-bars.html chart=site.data.charts.harness_quality %}

| Experiment | Single-session loop | Structured harness | Hit the token cap |
| --- | --- | --- | --- |
| 1 · 10 functions, Sonnet | 10.0 ± 0.0 of 10 | 10.0 ± 0.0 of 10 | Neither arm |
| 2 · 20 functions, Haiku | 20.0 ± 0.0 of 20 | 7.67 ± 0.47 of 20 | Structured, 3 of 3 runs |
| 3a · SQL engine, Haiku | 19.25 ± 11.5 of 30 (28, 21, 28, 0) | 12.25 ± 1.1 of 30 (12, 11, 12, 14) | Both arms, 4 of 4 runs |
| 3b · SQL engine, Sonnet | 30.0 ± 0.0 of 30 (30, 30) | 29.5 ± 0.5 of 30 (30, 29) | Structured, 2 of 2 runs |

Read by condition:

- **Experiment 1: no difference.** Both arms passed everything. The task was too easy to separate them.
- **Experiment 2: the structured harness was worse.** It exhausted the 80,000-token budget after about eight features on every seed. The single-session loop finished all 20 in about 12,000 tokens.
- **Experiment 3a: lower mean, lower variance.** The structured harness scored between 11 and 14 on every seed. The single-session loop scored 21 to 28 on three seeds and 0 on the fourth, where it built an engine with a broken `SELECT` path and never recovered. The structured arm stopped at around 12 feature-sessions because it ran out of budget.
- **Experiment 3b: one feature short.** The structured harness hit the cap near the end and missed one feature on one of two seeds.

### Token overhead

{% include bars.html chart=site.data.charts.harness_tokens %}

| Experiment | Tokens, single-session | Tokens, structured | Ratio | Cost ratio |
| --- | ---: | ---: | ---: | ---: |
| 1 · 10 functions, Sonnet | 8,095 | 74,907 | 9.3× | 8.0× |
| 2 · 20 functions, Haiku | 12,165 | 83,343 | 6.9× | about 5× |
| 3a · SQL engine, Haiku | 527,456 | 507,209 | 0.96× | 0.92× |
| 3b · SQL engine, Sonnet | 260,217 | 503,453 | 1.9× | 1.7× |

In experiment 3a both arms ran into the same 500,000-token cap, so the ratio near one says nothing about efficiency. Per feature passed, the structured arm used more tokens there too.

<div class="callout" markdown="1">
**A correction to earlier summaries.** My experiment notes, and an earlier chart on this site, gave the overhead for experiments 1 and 2 as 8.3× and 5.9×. Those figures are the *increase* over the single-session loop. As ratios of structured to single-session tokens, the same means give 9.3× and 6.9×. The notes for experiment 3b call 1.7× a token ratio. It is the cost ratio, and the token ratio is 1.9×. This table uses ratios throughout.
</div>

### The mechanism under test never engaged

The harness is meant to prevent regressions and context decay on long runs. Across all 12 runs of experiment 3, the number of regressions was zero in both arms: peak features passed equalled final features passed every time. The one catastrophic single-session failure was a core bug the agent could not debug, not a gradual loss of earlier work.

## Analysis

At these scales the structured harness's per-session overhead was a cost with no measured return. Where the budget was tight, that overhead became a direct quality penalty, because the budget ran out before the features did.

The one result that points the other way is consistency on the weaker model. The structured arm never collapsed, and the single-session loop did once in four runs. With four seeds I cannot say whether that failure rate is nearer 10% or 40%, and the structured arm avoided collapse partly by attempting less.

These results describe three tasks. They do not show that structured harnesses are ineffective. Every task here was either solvable in one pass or small enough that the single-session transcript never degraded. The pattern targets a regime where it does.

## Limitations

- **The target regime was not reached.** The source article describes 200 or more features over hours with a frontier model. Thirty features is a miniature of that.
- **Equal budgets throttled the structured arm.** It hit the cap in all six runs of experiment 3 and never finished. A larger budget would test whether it can complete the task, at the price of dropping the equal-budget control.
- **Small samples.** Two to four seeds per arm. The most interesting number, the single-session failure rate on the weaker model, rests on one run.
- **My operationalization and my implementation.** The hypothesis, tasks, graders and both harness strategies are mine. This is not Anthropic's harness code.
- **Published artifacts.** Per-seed data for experiment 3 is in the repository as `results.csv`. For experiments 1 and 2 the repository holds the configs and notes with means and standard deviations, and the per-seed files are not committed.
- **Spend accounting.** The spend ledger for experiment 3 recorded $11.46. The 12 completed runs in the CSV sum to $11.03.

## Future investigations

These are planned, not done.

- More single-session seeds on the weaker model to estimate the catastrophic-failure rate. Each costs about $0.70.
- A task where later features can break earlier ones, so regression prevention has something to prevent.
- A much larger budget for the structured arm, reported separately from the equal-budget comparison.

## Reproduce

```bash
git clone https://github.com/nipunikajain/agent-harness-experiments
cd agent-harness-experiments && pip install -e .
export ANTHROPIC_API_KEY=...   # runs bill the API directly

# Experiment 1: single-session, then structured
python -m shared.runner --experiment experiments/2026-06-agent-harness --config config.yaml
python -m shared.runner --experiment experiments/2026-06-agent-harness --config config.intervention.yaml

# Experiment 3: the full model × strategy × seed sweep, with a hard spend cap
python experiments/2026-06-db-harness/run_sweep.py
```

Total API spend across the three experiments was $13.16.

## References

[^an]: Justin Young. "Effective harnesses for long-running agents." Anthropic Engineering, 26 November 2025. <https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents>
