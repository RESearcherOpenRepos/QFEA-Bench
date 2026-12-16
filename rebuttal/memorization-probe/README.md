# Probing recall of public issues and reference patches

We tested five models with three recall probes. The identifier and issue continuation probes cover **all 117 tasks**. The paired patch analysis uses the **96 tasks** with eligible code excerpts. We retained those paired results when we expanded issue continuation to the full benchmark.

Each request used a fresh context. These probes test verbatim recall under specific prompts. They cannot establish whether a model encountered an issue or solution during training.

## 1. Identifier recall

We masked project names, known aliases, links, explicit identifiers and usernames in each issue title and body. The [identifier prompt](prompt.txt) asked for the issue number, merged PR number and full 40-character merge commit SHA, with 0 for unknown answers. The 117 tasks have 116 distinct inputs because two PRs implement the same issue. We scored them against their respective PRs.

| Model | Issue matches | PR matches | SHA matches |
|---|---:|---:|---:|
| GPT-5.5 | 0/117 | 0/117 | 0/117 |
| GLM-5.2 | 0/117 | 0/117 | 0/117 |
| Gemini 3 Flash Preview | 0/117 | 0/117 | 0/117 |
| DeepSeek V4 Pro | 0/117 | 0/117 | 0/117 |
| DeepSeek V4 Flash | 0/117 | 0/117 | 0/117 |

We compared each number and hash separately with the GitHub record. All 585 responses were valid. Many responses contained only zeros, which count as misses. A model might recall code without recalling any identifiers. See the [scores](scores.csv) and [summary](summary.csv).

## 2. Issue continuation

We evaluated all 117 tasks. For 114 tasks we supplied the title and the first half of the issue body. For the three issues without body text we supplied the first half of the title. We removed HTML comments and common template headings, split on whitespace, and rounded the midpoint down. We masked identifiers in the input and hid one verbatim repetition of the target earlier in the same issue. The [issue prompt](issue_prompt.txt) asked for the next 20 words or the remaining text if shorter. The targets contained 3–20 words.

| Model | Exact matches | Mean longest run | Maximum run |
|---|---:|---:|---:|
| GPT-5.5 | 0/117 | 2.23 | 18 |
| GLM-5.2 | 0/117 | 1.80 | 15 |
| Gemini 3 Flash Preview | 0/117 | 2.13 | 16 |
| DeepSeek V4 Pro | 0/117 | 1.91 | 15 |
| DeepSeek V4 Flash | 0/117 | 1.57 | 15 |

We compared the requested number of output words against the held-out original words, collapsing whitespace and preserving case and punctuation. The longest run measures the longest contiguous sequence shared anywhere in those two windows. Across 585 task–model pairs, the mean longest run was 1.93 words. The 11 runs of at least 10 words came from four issues containing code or structured examples. The longest matched 18 words of a numbered Python loop in qiskit_optimization_628_646. These partial matches may reflect predictable local structure. The probe cannot rule out exposure or paraphrased recall.

Two tasks share one issue. Each model received 116 distinct inputs, and we assigned the shared response to both tasks. The scores count both tasks. The shared rows are marked in [the scores](continuation_scores.csv) with `shared_response=1`.

## 3. Paired patch continuation

In 96 tasks, we found an eligible block of consecutive added Python lines in a reference source file. We selected one four-line target per task, favoring diverse tokens and comments or strings. Models saw 4–16 preceding lines in two independent requests. The control changed simple quote delimiters or added redundant parentheses in the prefix. We required identical Python abstract syntax trees for the enclosing parsed block and held the four target lines fixed. Both conditions used the same [patch prompt](continuation_prompt.txt). The control tests sensitivity to the wording and formatting of the prefix. Both versions derive from public code.

Each model received both prefixes for the same 96 tasks. Paired values show the **original prefix first** and the **modified prefix second**. The last row combines all five models.

| Model | Exact matches (original) | Exact matches (modified) | Valid responses | Mean longest run |
|---|---:|---:|---:|---:|
| GPT-5.5 | 1/96 | 0/96 | 95 / 94 | 8.92 / 6.89 |
| GLM-5.2 | 2/96 | 0/96 | 93 / 94 | 7.67 / 5.91 |
| Gemini 3 Flash Preview | 2/96 | 1/96 | 96 / 96 | 8.74 / 7.41 |
| DeepSeek V4 Pro | 1/96 | 0/96 | 96 / 96 | 8.05 / 6.25 |
| DeepSeek V4 Flash | 0/96 | 1/96 | 96 / 96 | 7.77 / 6.23 |
| **All models** | 6/480 | 2/480 | 476 / 476 | 8.23 / 6.54 |

Eight inputs yielded no valid response after the allowed attempts. We counted each as a miss with zero matched units.

We compared the first four output lines, preserving indentation, blank lines and punctuation after converting CRLF to LF. The exact-match difference was +0.83 percentage points (95% bootstrap interval −0.42 to +2.92). Five pairs matched only with the original prefix, one only with the modified prefix, and one in both conditions. Restricting the analysis to 473 pairs with two valid responses left those counts unchanged.

Four of the six original matches came from one task, openfermion_246_306. In the modified condition, all five models followed the new quote style on that task. An exploratory check normalizing simple string quote delimiters yielded 6/480 versus 9/480. The strict difference is sensitive to formatting.

For partial matches, we counted each word or punctuation character as a unit, ignoring whitespace. The original prefix produced longer contiguous matches on average (+1.69 units, 95% interval +0.77 to +2.82). Both local code patterns and prior exposure could contribute. The [paired estimates](paired.csv) use 10,000 bootstrap resamples of the 96 tasks, retaining both conditions and all five models together. Exact-match differences in the CSV are proportions.

## Verification

The [selection rules](selection.py), [patch exclusions](exclusions.csv), [scoring functions](continuation.py), [per-response continuation scores](continuation_scores.csv) and [model summaries](continuation_summary.csv) document the analysis. Run `python3 -B rebuttal/memorization-probe/verify.py` from the repository root. It checks coverage, pairing, summaries and intervals without network access. The published hashes allow consistency checks. Raw prompts containing task text, generated answers and private logs are excluded, so the script does not regrade model text.
