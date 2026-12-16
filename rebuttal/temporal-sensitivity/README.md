# Temporal sensitivity by pull request merge date

**Neither temporal split shows a statistically significant decline in pooled resolution rates on newer tasks.** The observed rates were slightly higher in both newer groups. Both 95% confidence intervals for the difference include zero and allow for substantial declines as well as increases.

## Earlier and newer tasks

Each cutoff is January 1 at 00:00 UTC. The newer group includes pull requests merged on or after the cutoff. Each comparison uses all 117 tasks and the same 15 agent–LLM settings. The 10 tasks merged in 2025 or later are a subset of the 19 merged in 2024 or later.

| Cutoff | Earlier tasks | Newer tasks | Earlier resolution | Newer resolution | Newer − earlier, pp (95% CI) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024-01-01 | 98 | 19 | 543/1,470 (36.9%) | 108/285 (37.9%) | +1.0 [−15.5, +17.9] |
| 2025-01-01 | 107 | 10 | 591/1,605 (36.8%) | 60/150 (40.0%) | +3.2 [−19.0, +25.5] |

Resolution rates count resolved task–setting pairs under the 100-step budget. Missing submissions count as unresolved. Differences use unrounded rates and are expressed in percentage points (pp).

The archive lacks consistent timing and billing records for each task’s final valid submission attempt, so we omit both means. This analysis required no new model calls.

For each cutoff, we resample tasks with replacement within each group 20,000 times, keeping all 15 settings for a task together. The intervals use the 2.5th and 97.5th percentiles of the resulting differences. [Pooled and per-agent results](resolution_by_time.csv) · [Task dates and group membership](task_membership.csv) · [Repository counts](repositories.csv)

## What the comparison can establish

The offline evaluation withholds reference patches and hidden feature tests. A public patch may nevertheless have appeared in training data before the evaluation. A PR can also be public before it merges. The dates above define benchmark subsets and do not establish model training cutoffs. The newer groups are small and differ in repository mix and task difficulty. These comparisons cannot establish equivalent performance or rule out memorization.

## Findings by research question

- **RQ1.** Mini-SWE-Agent with GPT-5.5 ranked first in each newer group, tying with OpenHands with GPT-5.5 in the 2024 split. Its advantage over OpenHands did not extend to every model in either newer group. [Results by setting](rq1_settings.csv)
- **RQ2.** Strong-specificity tasks had lower resolution rates than medium-specificity tasks in 13 of 15 settings in the 2024 newer group and 14 of 15 in the 2025 newer group. No setting resolved a large-patch task in either newer group. The adjusted model has 18 parameters and only 19 or 10 task clusters in these groups, so its uncertainty estimates warrant caution. [Task groups](rq2_cells.csv) · [Regression coefficients](rq2_coefficients.csv) · [Diagnostics](diagnostics.json)
- **RQ3.** In the newer groups, resolution was lower for tasks with quantum-semantic feature tests by 12.4 and 27.8 pp, respectively. Both confidence intervals include zero. The full-benchmark ranking of test pass rates changed in the newer groups. When pooling all settings and counting each test separately, quantum-semantic tests had the highest pass rate in both newer groups. Giving each contributing task equal weight within each category reversed that ranking. [Task-level contrasts](contrasts.csv) · [Test-level rates](rq3_tests.csv)
- **RQ4.** The newer groups contained six and three tasks unresolved by every setting, respectively. Contract implementation errors led all three categories in the first group. In the second, representation conversion led among interface and quantum-semantic failures, each drawn from just two tasks. [Failure counts](rq4_causes.csv) · [Contributing tasks](rq4_tasks.csv)

[Summary across all four RQs](summary.csv) · [Original task–setting outcomes](../../rq/rq2/results/current/regression_data.csv)

## Verify the temporal comparison

Run the [verification script](verify.py) from the repository root with NumPy from the [analysis requirements](../../docs/analysis-requirements.txt). It checks the dates and task counts against the released index and membership file, then recomputes all pooled and per-agent differences and intervals from the recorded outcomes.

```sh
python rebuttal/temporal-sensitivity/verify.py
```
