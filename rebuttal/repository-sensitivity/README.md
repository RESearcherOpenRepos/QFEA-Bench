# Leave-one-repository-out sensitivity analysis

We report results for the full benchmark and for each subset that omits one repository. Each row uses the original task labels and evaluation records across all 15 agent–LLM settings. The subsets overlap, so the rows describe sensitivity to repository composition and do not constitute independent replications.

**What stayed stable.** Mini-SWE-Agent with GPT-5.5 ranked first throughout. Contract implementation errors remained the leading cause in every constraint category. The adjusted odds ratio for patch size stayed between 0.40 and 0.52.

**What varied.** Tasks with strong quantum specificity and tasks with quantum-semantic feature tests consistently had lower resolution rates than their respective comparison groups. Both associations were weakest when Qiskit Nature was omitted. That exclusion also changed the ranking of representation conversion among quantum-semantic failures.

## Results by omitted repository

RQ1 shows the best setting’s resolution rate. RQ2 reports adjusted odds ratios (ORs) for strong versus medium quantum specificity and for a one-standard-deviation increase in patch size. RQ3 shows the resolution rate for tasks without quantum-semantic feature tests minus the rate for tasks with them, in percentage points (pp). RQ4 shows the share of observed quantum-semantic failures attributed to representation conversion.

| Repository omitted | Tasks | RQ1 resolved | RQ2 specificity OR | RQ2 patch OR | RQ3 gap (pp) | RQ4 conversion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None (full benchmark) | 117 | 59.0% | 0.34 | 0.47 | 25.0 | 31.3% |
| Qiskit Nature | 68 | 64.7% | 0.57 | 0.52 | 12.0 | 14.5% |
| Qiskit Machine Learning | 93 | 57.0% | 0.43 | 0.45 | 17.7 | 32.8% |
| OpenFermion | 105 | 59.0% | 0.26 | 0.46 | 30.8 | 29.6% |
| Qiskit Optimization | 107 | 58.9% | 0.35 | 0.40 | 24.7 | 33.5% |
| PennyLane | 110 | 58.2% | 0.29 | 0.50 | 25.0 | 32.3% |
| Tequila | 114 | 57.9% | 0.35 | 0.47 | 25.1 | 31.3% |
| OpenQAOA | 114 | 58.8% | 0.31 | 0.49 | 26.2 | 31.7% |
| sQUlearn | 114 | 60.5% | 0.31 | 0.51 | 28.6 | 31.3% |
| Qiskit Finance | 115 | 58.3% | 0.33 | 0.47 | 26.4 | 31.3% |
| Tangelo | 115 | 59.1% | 0.34 | 0.47 | 25.7 | 31.3% |
| qiskit-addon-sqd | 115 | 58.3% | 0.33 | 0.47 | 25.6 | 31.3% |

[Download the full summary, including confidence intervals and counts](summary.csv).

The archive lacks consistent timing and billing records for each task’s final valid submission attempt, so we omit both means. This analysis required no new model calls.

## Interpretation by research question

### RQ1 · Overall capability

Mini-SWE-Agent with GPT-5.5 resolved 59.0% of tasks on the full benchmark. Its resolution rate ranged from 57.0% to 64.7% across exclusions under the 100-step budget. Other comparisons were less stable. Mini-SWE-Agent outperformed OpenHands on all five models in eight of the eleven subsets. Without Qiskit Nature, it led on four models and tied on DeepSeek-V4-Pro.

[Results by setting and step budget](rq1_settings.csv)

### RQ2 · Task difficulty

In every subset, all 15 settings resolved a smaller proportion of strong-specificity tasks than medium-specificity tasks. The adjusted specificity OR ranged from 0.26 to 0.57. Omitting Qiskit Nature moved the estimate from 0.34 (95% CI 0.18–0.64) to 0.57 (0.25–1.29). This was the only exclusion for which the interval included one. The patch-size interval remained below one throughout.

The logistic model retains the original standardization, controls for test count and agent–LLM setting, and includes both specificity and patch size. Standard errors are clustered by task. The model does not include repository fixed effects.

[Task groups](rq2_cells.csv) · [Regression estimates and confidence intervals](rq2_coefficients.csv)

### RQ3 · Quantum-semantic feature tests

The gap remained positive across exclusions, ranging from 12.0 percentage points without Qiskit Nature to 30.8 without OpenFermion. Omitting Qiskit Nature reduced the full-benchmark gap of 25.0 points (95% CI 12.6–37.0) to 12.0 (−4.1 to 27.9). This was the only exclusion for which the interval included zero. The corresponding rates were 50.1% (248/495) without quantum-semantic feature tests and 38.1% (200/525) with them.

The intervals use 20,000 bootstrap samples drawn by task within each group, keeping each task’s settings together.

[Resolution counts and bootstrap intervals](summary.csv)

### RQ4 · Failure causes

Contract implementation errors ranked first in general semantics, interface, and quantum semantics under every exclusion. Representation conversion ranked second among quantum-semantic failures in ten subsets. Without Qiskit Nature, it ranked fourth and its share fell from 31.3% (277/885) to 14.5% (25/172). The remaining 172 observations came from nine tasks.

Within application semantics, omitting Qiskit Nature reduced the share attributed to representation conversion from 31.3% (102/326) to 4.9% (3/61). Only three tasks contributed to the latter estimate. A single task can contribute multiple failures across tests and settings, so these shares describe observed failures rather than the prevalence of defects across tasks.

[Failure counts by category and subcategory](rq4_causes.csv)
