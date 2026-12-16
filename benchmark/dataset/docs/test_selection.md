# Test selection

[Dataset guide](../README.md) · [Task construction](construction.md) · [Validation commands](construction.md#validate-the-task-and-update-the-index)

Feature tests (F2P) fail on the base revision and pass on the reference revision. Regression tests (P2P) pass on both. Select tests at the pytest item level.

The test scope must lock both the target capability and nearby existing
behavior. `fail_pass` proves that the PR target behavior fails on base and
passes on patched. `pass_pass` proves that nearby existing behavior around the
same change area is not broken. Both groups prioritize stability,
reproducibility, and validation value. Use exact pytest selectors by default,
and always narrow to case-level nodeids. Each selector in `file_list` must
correspond to an actual pytest item or test case. Do not use plain file-path
selectors, class nodeids, or fuzzy `-k` selection. While selecting tests, also
record the user-visible behavior and entry points locked by those selectors for
later `task.requirements` and `task.interface` writing.

## Feature tests (F2P)

- Select only from tests added or modified by the PR.
- Each selected selector must directly cover the issue/PR target behavior,
  rather than broadening to whole-repository regression or remote integration
  scenarios.
- Patched must pass three consecutive runs; base must fail three consecutive
  runs; and the base failure reason must stably reflect a target-feature defect.
  Prefer cases that directly lock the target capability gap. If the first
  observed failure exposes compatibility, data-structure, or interface absence
  on the same functional path as the requirement, it may also be included.
- This is a per-selector hard constraint, not a coarse whole-command
  constraint. Every selector written to `validation.*.fail_pass.file_list` or
  `FAIL_PASS_TEST_PATHS` must individually satisfy patched 3/3 passed and base
  3/3 failed. Do not mix selectors that pass on base into fail-pass and rely on
  other selectors in the same command to make the overall exit code fail.
- If the official `base fail-pass` summary contains a mix of `passed` and
  `failed` / `error`, immediately return to selector-level review and remove
  selectors that pass on base.
- Use function nodeids, test-method nodeids, or parameterized case nodeids.
  Even if multiple cases share the same validation entry point, enumerate each
  case-level nodeid. Do not use plain file-path selectors or class nodeids. If a
  PR adds or modifies an entire test file, still enumerate the case-level
  nodeids that actually validate the target behavior.
- Do not subjectively remove target behavior because of test count, run cost, or
  implementation difficulty. Cost is handled uniformly by the 120-second
  validation threshold.

## Regression tests (P2P)

- By default, select existing cases from the fail-pass directory or nearby test
  directories that natively exist on both base and patched.
- Prioritize relevance in this order: same module, same class, same fixture,
  same public API, same data structure, same algorithm path, or same optional
  dependency/export entry point.
- When relevance, stability, and cost are acceptable, include all testcase-level
  selectors related to the target behavior instead of selecting only a few smoke
  tests. If all relevant cases in a neighboring test class cover the same old
  behavior surface and run cheaply, keep the relevant cases in that class.
- Do not add unrelated cases only to increase count. Cross-directory
  integration tests or full-repo tests should be included only when necessary
  and explainable.
- Each selected case must pass three consecutive real executions on both base
  and patched. Skipped, xfailed, xpassed, deselected, or not-run cases do not
  count as valid pass-pass.
- Exclude or narrow a candidate to smaller case-level selectors only when it is
  unrelated, unstable, irreproducible, hard to fix environmentally, dependent on
  external services, platform-sensitive, too expensive, or makes a single
  pass-pass validation command approach or exceed the cost threshold. Record the
  tradeoff in notes.
- If the same directory has no suitable case, use `[]`. Do not configure
  base-only pass-pass selectors; base and patched use the same pass-pass
  selector set.

## Record test selectors

Write selectors as case-level nodeids, for example
`test/foo/test_bar.py::test_function`,
`test/foo/test_bar.py::TestClass::test_case`, or
`test/foo/test_bar.py::TestClass::test_case[param]`. Do not write plain file
paths or class nodeids into samples. `validation.*.*.file_list` in
`sample.json` and Docker `FAIL_PASS_TEST_PATHS` / `PASS_PASS_TEST_PATHS` both
store selector lists. When a selector contains `::`, pytest runs the full
selector; when checking out patched test files, use only the file path before
`::`.

## Verify stability

If candidate tests fail on patched, debug the environment first instead of
excluding them immediately. Check missing dependencies, dependency versions,
pytest configuration, platform differences, external services, and PR-era CI
floating dependencies such as `git+https://...`, `main`, or `master`. When
needed, pin upstream dependencies to the latest commit visible at the PR head
time. Exclude and record the reason only after confirming that the historical
environment still cannot pass stably, or that a dependency/service cannot be
reasonably reproduced.

Before writing fail-pass or pass-pass selectors into a sample, run three
stability trials. Only selectors whose three results fully match expectations
may be admitted. To save time, the three trials for the same side and same test
set may be launched in parallel, but the three processes must be independent
and each result must be recorded separately. If parallel execution reveals
resource-contention instability, switch to serial review before deciding. The
final validation stage still records one official summary and duration for each
of the four validation commands; the three trials are used for scope screening,
and trial results and exclusion reasons go into notes.

`summary` should record only pytest item results and duration aligned with the
number of `file_list` entries, such as `10 passed in 11.49s`,
`2 failed in 3.12s`, or the core reason for a collection/import error. Do not
copy warnings, subtests, or pytest-plugin auxiliary statistics into the summary.
If a pytest item internally contains `unittest.subTest`, subtest failure means
that selector does not satisfy a pass result. Summarize it at selector level, for
example `2 selected selectors failed via 12 subtest failures in 5.33s`, rather
than copying plugin output such as `12 failed, 2 passed`, which would be
misleading. In ordinary non-plugin cases, `base fail-pass` summaries should not
include passed items.

Test cost determines whether a sample is executable; it must not be used to
arbitrarily weaken the validation target. The official validation commands for
`patched fail-pass`, `base fail-pass`, `patched pass-pass`, and
`base pass-pass` should each stay below the validation-stage threshold. During
pass-pass selection, narrow by relevance and cost from low to high: keep stable
same-module, same-class, or same-API cases, and exclude the most expensive,
least relevant, externally dependent, or environment-sensitive cases. Exclude
the sample only when compliant narrowing cannot resolve the issue.
