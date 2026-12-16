# Paired comparisons of Table 2 resolution rates

We matched all configurations by task ID across the same 117 tasks. We focus on the 100-step column of Table 2. **Both interactive agents achieved higher resolution rates than AutoCodeRover for every model. Within each agent, resolution rates also varied significantly across models.** These results support RQ1’s finding that both agent and model choice matter for feature resolution.

## 1. Interactive agents versus AutoCodeRover with the model fixed

The ten paired differences range from 20.5 to 36.8 percentage points (pp). All ten pointwise 95% confidence intervals exclude zero, and all ten Holm-adjusted exact McNemar p-values are below 0.001.

Mini denotes Mini-SWE-Agent, OH denotes OpenHands, and ACR denotes AutoCodeRover. ACR used its native workflow. The column label identifies the Table 2 results and does not imply equal computational budgets. Each row compares A with B using the same model. The two “only” counts show how many tasks one system resolved and the other missed. The rate difference is A minus B.

| A vs B | Model | Resolved A / B | A only / B only | Difference (pp) | 95% CI (pp) | Holm p |
|---|---|---:|---:|---:|---:|---:|
| Mini vs ACR | GPT-5.5 | 69 / 33 | 39 / 3 | +30.8 | [21.4, 40.2] | 3.32e-07 |
| Mini vs ACR | GLM-5.2 | 59 / 16 | 46 / 3 | +36.8 | [27.4, 46.2] | 4.61e-09 |
| Mini vs ACR | Gemini-3-Flash | 50 / 24 | 29 / 3 | +22.2 | [13.7, 30.8] | 0.000135 |
| Mini vs ACR | DeepSeek-v4-Pro | 53 / 16 | 38 / 1 | +31.6 | [23.1, 40.2] | 9.46e-09 |
| Mini vs ACR | DeepSeek-v4-Flash | 51 / 16 | 36 / 1 | +29.9 | [21.4, 38.5] | 3.37e-08 |
| OH vs ACR | GPT-5.5 | 62 / 33 | 32 / 3 | +24.8 | [16.2, 33.3] | 2.3e-05 |
| OH vs ACR | GLM-5.2 | 55 / 16 | 39 / 0 | +33.3 | [24.8, 41.9] | 2.44e-10 |
| OH vs ACR | Gemini-3-Flash | 48 / 24 | 27 / 3 | +20.5 | [12.0, 29.1] | 0.000438 |
| OH vs ACR | DeepSeek-v4-Pro | 52 / 16 | 37 / 1 | +30.8 | [22.2, 39.3] | 1.76e-08 |
| OH vs ACR | DeepSeek-v4-Flash | 47 / 16 | 32 / 1 | +26.5 | [17.9, 35.0] | 4.59e-07 |

[Ten comparisons with ACR and paired 95% confidence intervals](agents_vs_acr.csv)

## 2. Model differences with the agent fixed

Within each agent, we tested whether the five models had the same resolution probability on matched tasks. [Cochran’s Q test](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.cochrans_q.html) detected an overall difference for each agent after Holm correction across the three tests. The table shows resolved task counts out of 117. Each test has four degrees of freedom.

| Agent | GPT-5.5 | GLM-5.2 | Gemini-3-Flash | DeepSeek-v4-Pro | DeepSeek-v4-Flash | Q | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mini | 69 | 59 | 50 | 53 | 51 | 21.13 | 0.000597 |
| OH | 62 | 55 | 48 | 52 | 47 | 15.45 | 0.003849 |
| ACR | 33 | 16 | 24 | 16 | 16 | 24.00 | 0.000240 |

[Overall tests by agent](cochran_q.csv) · [All 30 within-agent model comparisons and paired 95% confidence intervals](models_within_agent.csv)

### Pairwise model differences

The overall test asks whether any model differs. The intervals below quantify specific differences in resolution rates. Each row compares GPT-5.5 with the named model for the same agent. The full CSV above includes all ten pairs for each agent. Significance decisions use Holm-adjusted p-values. The 95% intervals are pointwise, so an interval can exclude zero even when the adjusted test does not reach significance.

| Agent | GPT-5.5 vs | Difference (pp) | 95% CI (pp) | Holm p |
|---|---|---:|---:|---:|
| Mini | GLM-5.2 | +8.5 | [1.7, 16.2] | 1 |
| Mini | Gemini-3-Flash | +16.2 | [7.7, 24.8] | 0.0404 |
| Mini | DeepSeek-v4-Pro | +13.7 | [5.1, 22.2] | 0.156 |
| Mini | DeepSeek-v4-Flash | +15.4 | [7.7, 23.9] | 0.0251 |
| OH | GLM-5.2 | +6.0 | [-1.7, 13.7] | 1 |
| OH | Gemini-3-Flash | +12.0 | [4.3, 19.7] | 0.178 |
| OH | DeepSeek-v4-Pro | +8.5 | [0.9, 16.2] | 1 |
| OH | DeepSeek-v4-Flash | +12.8 | [6.0, 20.5] | 0.0641 |
| ACR | GLM-5.2 | +14.5 | [6.8, 22.2] | 0.0239 |
| ACR | Gemini-3-Flash | +7.7 | [-0.9, 16.2] | 1 |
| ACR | DeepSeek-v4-Pro | +14.5 | [6.8, 22.2] | 0.041 |
| ACR | DeepSeek-v4-Flash | +14.5 | [6.8, 22.2] | 0.041 |

GPT-5.5 had the highest observed resolution rate for all three agents in the 100-step column. Of its 12 comparisons with the four other models, five remained significant after Holm correction. These were against Gemini-3-Flash and DeepSeek-v4-Flash with Mini, and against GLM-5.2 and both DeepSeek models with ACR. None of the four differences with OH reached significance. At 30 steps, GPT-5.5 led each of the four alternatives significantly with both interactive agents.

## Supplementary comparisons

Mini resolved more tasks than OH for each model in the 100-step column. None of these five differences reached significance after correction. In the 30-step column, only the DeepSeek-v4-Flash difference reached significance (Mini +12.0 pp, adjusted p = 0.0249).

| A vs B | Model | Resolved A / B | A only / B only | Difference (pp) | 95% CI (pp) | Holm p |
|---|---|---:|---:|---:|---:|---:|
| Mini vs OH | GPT-5.5 | 69 / 62 | 13 / 6 | +6.0 | [-0.9, 13.7] | 1 |
| Mini vs OH | GLM-5.2 | 59 / 55 | 10 / 6 | +3.4 | [-3.4, 10.3] | 1 |
| Mini vs OH | Gemini-3-Flash | 50 / 48 | 11 / 9 | +1.7 | [-6.0, 9.4] | 1 |
| Mini vs OH | DeepSeek-v4-Pro | 53 / 52 | 7 / 6 | +0.9 | [-5.1, 6.8] | 1 |
| Mini vs OH | DeepSeek-v4-Flash | 51 / 47 | 11 / 7 | +3.4 | [-3.4, 10.3] | 1 |

[All 70 paired comparisons, including counts, rate differences, confidence intervals, and raw and adjusted p-values](contrasts.csv)

## Additional resolutions after step 30

The 30-step analysis applies a cutoff to the same recorded trajectories used for the 100-step analysis. Every task resolved by step 30 remains resolved at step 100 by construction. The quantity of interest is the proportion of all 117 tasks first resolved at steps 31–100. We report exact binomial (Clopper–Pearson) intervals for that proportion. A symmetric test of gains versus losses would be uninformative because losses are impossible. We restrict this comparison to the two interactive agents.

| Agent | Model | Resolved at 30 | Resolved at 100 | Additional tasks | Gain (pp) | 95% CI (pp) |
|---|---|---:|---:|---:|---:|---:|
| Mini | GPT-5.5 | 69 | 69 | 0 | 0.0 | [0.00, 3.10] |
| Mini | GLM-5.2 | 38 | 59 | 21 | 17.9 | [11.47, 26.12] |
| Mini | Gemini-3-Flash | 31 | 50 | 19 | 16.2 | [10.07, 24.19] |
| Mini | DeepSeek-v4-Pro | 28 | 53 | 25 | 21.4 | [14.33, 29.91] |
| Mini | DeepSeek-v4-Flash | 26 | 51 | 25 | 21.4 | [14.33, 29.91] |
| OH | GPT-5.5 | 61 | 62 | 1 | 0.9 | [0.02, 4.67] |
| OH | GLM-5.2 | 24 | 55 | 31 | 26.5 | [18.77, 35.45] |
| OH | Gemini-3-Flash | 43 | 48 | 5 | 4.3 | [1.40, 9.69] |
| OH | DeepSeek-v4-Pro | 20 | 52 | 32 | 27.4 | [19.52, 36.36] |
| OH | DeepSeek-v4-Flash | 12 | 47 | 35 | 29.9 | [21.80, 39.07] |

[Budget differences and intervals](budget_gains.csv)

## Statistical procedure

- **Outcome.** Each configuration contributes one binary resolution outcome per task. We retain all 117 tasks, including non-submissions as unresolved. Repeated runs and individual tests do not count as additional observations. The recorded outcomes reproduce all 30 resolution rates in Table 2.
- **Comparisons.** We hold either the model or the agent fixed. The 100-step column contributes 15 agent comparisons and 30 model comparisons. The 30-step column contributes 5 agent comparisons and 20 model comparisons for the interactive agents. ACR has no independent 30-step run.
- **Overall tests.** Cochran’s Q treats each task as a block and the five models as matched conditions. We use the chi-square approximation with four degrees of freedom and apply Holm correction to the three overall tests as a separate family.
- **Pairwise tests.** For each pair we use a two-sided exact McNemar test on the discordant counts. We apply Holm correction across all 70 tests together at a familywise level of 0.05. A nonsignificant result does not establish equivalence.
- **Intervals.** For each configuration comparison we resample whole task pairs with replacement. Each task contributes +1, 0, or −1 to the paired difference. We compute the bootstrap distribution of the sum over 117 draws by convolution and divide by 117 to obtain the rate difference. We report the 2.5th and 97.5th percentiles. All intervals are pointwise. We use adjusted p-values for significance decisions.
- **Scope.** Inference treats tasks as independent pairs. Tasks from the same repository may share characteristics. The [repository sensitivity analysis](../repository-sensitivity/) examines how results change when one repository is omitted. The tests here cover resolution rates only.
- **Time and cost.** The archive lacks consistent timing and billing records for each task’s final valid submission attempt, so we omit both means. This offline analysis required no new model calls or charges.

## Reproduction

Run `python3 rebuttal/paired-comparisons/analyze.py` from the repository root using the Python standard library. The script reads the [RQ1 records](../../rq/rq1/results/current/) and writes the comparison and budget CSVs above, the [task-level outcomes](task_outcomes.csv), and an [audit record with input hashes](audit.json). The task-level file includes both published columns for ACR for verification.
