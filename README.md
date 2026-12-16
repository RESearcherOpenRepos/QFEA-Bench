# QFEA-Bench

**FSE 2027 review artifact** for *Benchmarking LLM-Based Agents on Repo-Level Quantum Feature Implementation*

QFEA-Bench evaluates LLM-based coding agents on **117 quantum feature implementation tasks across 11 repositories**. The study covers three agents and five models.

[Review guide](docs/README.md) · [Task index](benchmark/dataset/samples/index.json) · [Research results](rq/README.md) · [Rebuttal supplements](#rebuttal-supplements) · [Run new experiments](#run-new-experiments)

## Rebuttal supplements

### Benchmark coverage and robustness

- [Repository distribution](rebuttal/repository-distribution/README.md) lists languages, frameworks, and task counts by repository.
- [Repository sensitivity](rebuttal/repository-sensitivity/README.md) shows how the findings for RQ1–RQ4 change when we exclude each repository in turn.

### Agent and model comparisons

- [Paired comparisons for Table 2](rebuttal/paired-comparisons/README.md) report differences in resolution rates, 95% confidence intervals, and Holm-adjusted p-values across the same 117 tasks.

### Potential memorization

- [Temporal sensitivity](rebuttal/temporal-sensitivity/README.md) compares resolution rates by pull request merge date using the start of 2024 and 2025 as separate cutoffs.
- [Memorization probes](rebuttal/memorization-probe/README.md) test whether models can recall identifiers, complete issue descriptions, and reproduce code from reference patches.

## Verify the published results

Start with the [offline checks](docs/README.md#1-check-the-cohort-and-preserved-evidence). They use Python 3.10 or newer and require no Docker service or model API calls.

| Research question | Where to look |
| --- | --- |
| RQ1 · Which tasks did the agents resolve? | [Performance table](rq/rq1/results/current/rq1_step_cap_main_table.csv) · [Evaluation records](rq/rq1/results/current/evaluations/) |
| RQ2 · Which task characteristics are associated with difficulty? | [Task characteristics](rq/rq2/results/current/engineering_complexity.csv) · [Regression coefficients](rq/rq2/results/current/regression_coefficients.csv) |
| RQ3 · Which requirements do the tests check? | [Annotation criteria](rq/rq3/README.md) · [Pass rates and summaries](rq/rq3/results/summary/) |
| RQ4 · Why do implementations fail? | [Review protocol](rq/rq4/README.md#review-protocol) · [Failure observations](rq/rq4/results/rq4_dominant_testcases/failure_observations.csv) |

To reproduce the paper, [regenerate the results](rq/README.md#regenerate-current-results) using the [117-task index](benchmark/dataset/samples/index.json). The [revision history](rq/rq1/results/cohort_revision_20261002/README.md) explains why task IDs 117 and 119 were excluded.

## Explore the benchmark

- [Repository selection](benchmark/dataset/repo_selection/README.md) documents the search and screening criteria.
- [Task construction](benchmark/dataset/README.md#construction-workflow) covers feature selection, quantum specificity, and test validation.
- [Inspect a task or failure](docs/README.md#4-inspect-a-task-or-failure) shows how to trace a task from its specification to the recorded outcomes.

## Run new experiments

1. [Set up the frameworks](docs/README.md#setup-for-new-experiments) and [build evaluation images](benchmark/dataset/docs/evaluation_images.md#build-order). New runs require Docker and model provider credentials.
2. Start with one task using the guide for [Mini-SWE-Agent](benchmark/evaluation/minisweagent/README.md), [OpenHands](benchmark/evaluation/openhands/README.md), or [AutoCodeRover](benchmark/evaluation/autocoderover/README.md).
3. Save predictions separately. Use `--stable-runs 3` to test each submitted patch three times. See [how test outcomes are recorded](benchmark/evaluation/README.md#exact-testcase-outcomes-in-benchmark-evaluations).

## Provenance and reuse

See [historical inputs and interpretation](rq/README.md#historical-inputs-and-interpretation) for earlier task sets, corrections, and limitations. Upstream repositories, frameworks, and datasets retain their original licenses and attribution requirements.
