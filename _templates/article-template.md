---
# Copy this file to _posts/YYYY-MM-DD-your-slug.md and fill it in.
# The slug becomes the URL: /research/your-slug/
title: "The question or claim, as a plain sentence"
short_title: "Short form for lists"            # optional
subtitle: "One sentence on what was done and on what."
description: "Shown in search results, LinkedIn previews and the article list. Two sentences."
date: 2027-01-15                                # publication date
experiment_date: 2027-01-10                     # optional: when the runs happened
kind: experiment                                # reproduction | experiment | review | explainer
track: agents                                   # optional series track: architecture | training | inference | agents | evaluation
tags: [tag-one, tag-two]
repo: https://github.com/nipunikajain/your-repo # optional: code and data
spend: "$0.00"                                  # optional: API or compute spend
math: false                                     # true loads KaTeX for $$...$$
image: /assets/og/your-slug.png                 # make it with tools/make-og.sh
question: "The research question in one sentence."
finding: "What the evidence showed, with its numbers. Leave out if there is no result yet."
scope: "What was tested, and the main limit on generalizing."
---

## Motivation

Why this question is worth the time. What decision or belief depends on the answer.

## Background

The concepts a reader needs. Put the mathematics here. Inline math is written
$$ a^2 + b^2 = c^2 $$ inside a sentence, and display math goes on its own lines:

$$
\mathrm{softmax}(z)_i = \frac{e^{z_i}}{\sum_j e^{z_j}}
$$

Cite the original paper where a claim first appears.[^ref1]

## Hypothesis

What you expected before running anything. Keep this as written even if the result contradicts it.

## Implementation

What you built, and what you reused. Say plainly if the implementation is yours and not the original authors'.

```python
def run(config: dict, seed: int) -> dict:
    """One run. Returns a flat dict of metrics."""
    ...
```

## Experimental design

Task, model, seeds, metric. State the single variable that changes between arms.

## Baselines and controls

| Arm | What changes | Role |
| --- | --- | --- |
| Baseline | Nothing | Reference |
| Intervention | The one variable | Under test |

## Results

Lead with the table. Add a chart only if it shows something the table does not.

<!-- To use one of the lines below, delete the comment markers and the raw / endraw tags around it. -->
<!-- Chart data lives in _data/charts.yml. One series: -->
<!-- {% raw %}{% include bars.html chart=site.data.charts.your_chart %}{% endraw %} -->
<!-- Two series, grouped: -->
<!-- {% raw %}{% include paired-bars.html chart=site.data.charts.your_paired_chart %}{% endraw %} -->
<!-- An image with a caption: -->
<!-- {% raw %}{% include figure.html src="/assets/img/your-figure.png" alt="What it shows" caption="Figure 1. Caption." %}{% endraw %} -->

| Arm | Metric | Std. dev. | n |
| --- | ---: | ---: | ---: |
| Baseline | 0.00 | 0.00 | 3 |
| Intervention | 0.00 | 0.00 | 3 |

State absolute differences, relative changes and percentage-point changes separately.

## Analysis

What the results mean, limited to the conditions tested. Report negative and null results as they are.

## Limitations

- Sample size.
- What was not controlled.
- Where the setup differs from the source.
- What would change the conclusion.

## Future investigations

Planned work, labelled as planned.

## References

[^ref1]: Author, A. "Title." Venue or arXiv id, year. <https://example.org>
