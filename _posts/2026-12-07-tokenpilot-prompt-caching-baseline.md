---
title: "How much of TokenPilot's cost saving is prompt caching?"
short_title: "TokenPilot against a prompt-caching baseline"
subtitle: "A three-arm reproduction on Claude Haiku 4.5 that separates a context-management framework's contribution from the caching any agent can switch on."
description: "I re-tested the TokenPilot paper's cost claim and added a standard prompt-caching baseline. The combined saving reproduced at 69.4%. Net of caching, it was 28.1%."
date: 2026-12-07
experiment_date: 2026-07-08
kind: reproduction
track: evaluation
tags: [context-engineering, prompt-caching, inference-cost, reproduction]
repo: https://github.com/nipunikajain/agent-harness-experiments/tree/master/experiments/2026-07-tokenpilot
spend: "$1.64"
math: true
image: /assets/og/tokenpilot.png
question: "When an agent already uses standard prompt caching, how much additional cost does TokenPilot's context management remove?"
finding: "On this task, caching plus TokenPilot cost 69.4% less than an uncached agent, inside the paper's reported range. Against an agent that already caches, the reduction was 28.1%."
scope: "One synthetic retrieval task, one model, three seeds per arm. My own implementation of the paper's mechanisms, not the authors' code or benchmarks."
---

## Motivation

Agent cost is mostly input tokens. Every turn re-sends the system prompt, the tool definitions and the growing transcript. Two things reduce that bill. Provider-side prompt caching charges a fraction of the input price for a prefix the provider has already seen. Context management changes what goes into the prompt in the first place.

Papers on context management usually report savings against an agent that does neither. That comparison answers "is this better than nothing". A team that already caches needs a different answer: what does the framework add on top?

## The paper

Xu et al. introduce TokenPilot, an inference-time context-management framework for long-horizon agents.[^tp] It has three mechanisms:

1. **Prefix stabilization.** Volatile runtime markers are replaced with static placeholders so the prompt prefix stays byte-identical and cache-resident.
2. **Observation reduction.** Deterministic rules strip markup, truncate and de-duplicate tool outputs before they enter the context.
3. **Lifecycle-aware eviction.** Completed context segments are purged in batches so the prefix is not mutated mid-stream.

The abstract reports cost reductions of 61% and 56% in isolated mode and 61% and 87% in continuous mode, on the PinchBench and Claw-Eval benchmarks, against an agent without this management.

Before spending money I checked the paper's provenance. It comes from a group with a verifiable earlier paper, LightMem, that shares several authors.[^lm]

## Hypothesis

If a large part of the reported saving comes from prompt caching becoming effective, then an agent that already uses standard prompt caching should see a much smaller reduction from adding TokenPilot.

This was a hypothesis going in. The results below support it for this setup only.

## Experimental design

**Task.** A referral-chain retrieval task. Each question is a chain of four registry documents. The start id is given, each document's main content points to the next id, and the last one names a destination city, which is the exact-match answer. Each document is about 3 KB of noisy HTML with navigation, a cookie banner, scripts and a footer. One run is five questions.

**Model.** `claude-haiku-4-5-20251001`, temperature 0.

**Seeds.** Three per arm. A seed is an independent sample, not a deterministic replay, because provider-side caching is not deterministic.

**Implementation.** I wrote the three mechanisms myself from the paper's description. I did not have the authors' code, models or benchmarks, so this is a directional test of the mechanism and not a re-run of their evaluation.

**Cost.** Billed dollars computed from the usage fields the API returns on every call, at Haiku 4.5 list prices per million tokens:

$$
C = \frac{1.00\,n_{\text{input}} + 1.25\,n_{\text{cache write}} + 0.10\,n_{\text{cache read}} + 5.00\,n_{\text{output}}}{10^{6}}
$$

## Baselines and controls

| Arm | Prompt caching | Observations | TokenPilot | Role |
| --- | --- | --- | --- | --- |
| No caching | Off | Raw | Off | The paper's reference point |
| Standard prompt caching | On | Raw | Off | The baseline I added |
| Caching + TokenPilot | On | Reduced | On | The intervention |

The second and third arms differ in exactly one config field, `tokenpilot.enabled`. Model, tasks, tools, seeds and the caching setup are identical. Caching uses one breakpoint on the static system and tools prefix and a rolling breakpoint on the conversation.

The system prompt is sized above Haiku 4.5's minimum cacheable prefix so that caching is active in both cached arms. The limitations section explains why that choice matters.

## Results

{% include bars.html chart=site.data.charts.tokenpilot_cost %}

| Arm | Cost per run (USD) | Std. dev. | Range across seeds | Accuracy | Cache hit rate |
| --- | ---: | ---: | --- | ---: | ---: |
| No caching | 0.15286 | 0.00008 | 0.15278 to 0.15297 | 5 / 5 | 0.00 |
| Standard prompt caching | 0.06505 | 0.00003 | 0.06501 to 0.06508 | 5 / 5 | 0.75 |
| Caching + TokenPilot | 0.04676 | 0.0042 | 0.04162 to 0.05181 | 5 / 5 | 0.81 |

The three cost ranges do not overlap.

### Three ways to state the saving

The same three numbers produce very different headlines, so each is stated separately.

| Comparison | Absolute saving per run | Relative reduction | Share of the uncached cost |
| --- | ---: | ---: | ---: |
| No caching → standard caching | $0.0878 | 57.4% | 57.4 points |
| Standard caching → caching + TokenPilot | $0.0183 | 28.1% | 12.0 points |
| No caching → caching + TokenPilot | $0.1061 | 69.4% | 69.4 points |

- **Relative to the uncached agent**, the combined setup costs 69.4% less. That is inside the 56–87% range the paper reports.
- **Relative to the caching baseline**, TokenPilot costs 28.1% less. This is the incremental value for a team that already caches.
- **In percentage points of the original uncached cost**, caching removes 57.4 points and TokenPilot removes a further 12.0. About 83% of the total dollar saving comes from switching caching on.

The 28.1% and the 12.0 points describe the same $0.0183. They differ because one divides by the caching baseline and the other by the uncached cost.

### Aggressive reduction triggers recovery calls

The framework gives the agent a `recover()` tool that fetches the full document when a reduced observation is not enough. I swept the reducer's truncation budget from the default down to a level that cuts the answer line out of every document.

{% include bars.html chart=site.data.charts.tokenpilot_stress %}

| Truncation budget | Accuracy | Cost per run (USD) | Mean turns per task | Recovery calls per run |
| --- | ---: | ---: | ---: | ---: |
| 600 characters (default) | 5 / 5 | 0.0218 | 5.0 | 0 |
| 130 characters | 5 / 5 | 0.0639 | 9.0 | 20 |
| 70 characters | 5 / 5 | 0.0667 | 9.0 | 20 |
| 35 characters | 5 / 5 | 0.0661 | 9.0 | 20 |

Once the truncation removed the answer, the agent called `recover()` for every document: 20 calls per run, which is four documents for each of five tasks. Turns per task rose from 5 to 9 and cost per run roughly tripled.

Accuracy did not drop, because the recovery tool restored what the reducer removed. The cost benefit did. Past a certain point, reducing observations costs money.

Absolute dollars in this sweep are lower than in the main table because the runs were back to back and the prompt cache was warm. Compare rows within the sweep, not against the main table.

## Analysis

The paper's directional claim reproduced on a different model and task: a managed, cached agent is far cheaper than an unmanaged, uncached one.

Most of that gap on this task is prompt caching, which is a provider feature and not part of the framework. The framework's own contribution over a caching baseline was real and smaller. It came from about 37% fewer cache-write tokens and about 12% fewer cache-read tokens, because reduced observations and a stable prefix mean less is written and re-read.

For a product decision the practical reading is that the baseline determines the headline. A team that has not enabled caching should do that first. A team that has should expect the smaller number, and should test the reducer's settings against recovery-call volume before trusting it.

## Limitations

- **Accuracy.** Every arm answered 5 of 5 tasks correctly on every seed. That covers one synthetic task type with exact-match answers and 15 task instances per arm. It does not show that the technique preserves accuracy in general.
- **Not the paper's setup.** Different model, different task, my implementation. The 69.4% landing in the paper's range is consistent with their result. It does not validate their specific numbers.
- **Setup-dependent magnitude.** The saving scales with prefix size, observation noise and chain length. Noisy 3 KB documents and four-hop chains favour reduction.
- **The effect can reverse.** In an earlier configuration with a system prompt below the provider's minimum cacheable length, observation reduction kept TokenPilot's prompt under the threshold while the baseline's larger transcript crossed it. TokenPilot was then more expensive per task ($0.0207 against $0.0146). I sized the prompt above the threshold for the main runs.
- **Bundled mechanisms.** One switch turns on all three mechanisms. Eviction rarely fires on four-hop chains. I did not run a per-mechanism ablation.
- **Small sample.** Three seeds per arm. The ranges are disjoint, but I report no significance test.
- **Caching variance.** TokenPilot's standard deviation is more than 100 times the baseline's because cross-task cache reuse sometimes misses within the cache lifetime.
- **Published artifacts.** The repository holds the code, configs, notes and the stress-sweep results file. The per-seed result files for the three main arms are not committed, so the main table is verified against the recorded notes and its own arithmetic.

## Future investigations

These are planned, not done.

- A per-mechanism ablation to separate prefix stabilization, reduction and eviction.
- Longer chains, where eviction should start to matter.
- Less noisy tool outputs, to find where reduction stops paying.
- A second provider with different cache thresholds and pricing.

## Reproduce

```bash
git clone https://github.com/nipunikajain/agent-harness-experiments
cd agent-harness-experiments && pip install -e .
export ANTHROPIC_API_KEY=...   # runs bill the API directly

E=experiments/2026-07-tokenpilot
python -m shared.runner --experiment $E --config config.vanilla_nocache.yaml  # no caching
python -m shared.runner --experiment $E --config config.yaml                  # standard caching
python -m shared.runner --experiment $E --config config.intervention.yaml     # caching + TokenPilot
```

Total API spend for the investigation, including threshold probes and the stress sweep, was $1.64.

## References

[^tp]: Buqiang Xu, Zirui Xue, Dianmou Chen, et al. "TokenPilot: Cache-Efficient Context Management for LLM Agents." arXiv:2606.17016, 2026. <https://arxiv.org/abs/2606.17016>
[^lm]: Jizhan Fang, Xinle Deng, Haoming Xu, et al. "LightMem: Lightweight and Efficient Memory-Augmented Generation." arXiv:2510.18866, 2025. <https://arxiv.org/abs/2510.18866>
