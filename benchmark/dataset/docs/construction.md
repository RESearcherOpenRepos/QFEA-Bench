# Task construction

[Dataset guide](../README.md) · [Repository selection](../repo_selection/README.md) · [Screening evidence](../repo_selection/issue_pr_screening_20260930/README.md)

Start with a closed feature request and the merged pull request that implements it. The [construction audit](../audits/construction_exclusions/README.md) covers the original seven repositories. The [extension records](../repo_selection/issue_pr_screening_20260930/construction/README.md) cover four additional repositories. The [active index](../samples/index.json) records the final selection after scope review.

## Prepare the sample directory

Each sample lives under:

```text
benchmark/dataset/samples/<repo>/<sample_id>/
```

Each sample must contain at least:

- `sample.json`
- `Dockerfile.repo-base`
- `Dockerfile`
- `run.sh`

`run.sh` is both the sample validation entry point and the shared execution
entry point reused by agents and evaluators. When creating or migrating a
sample, `run.sh` must support the evaluator-injected `MODEL_PATCH_FILE` and
`PREP_ONLY` protocol. If a non-empty `MODEL_PATCH_FILE` is provided, the script
must attempt `git apply` after checkout and cleanup, and explicitly print
`Patch applied: true` or `Patch applied: false (...)`. If `PREP_ONLY=1`, the
script should exit immediately after checkout, patch application, and any
required base-tree test-file preparation, without running pytest. Otherwise,
the evaluator cannot reliably record whether the model patch was applied.

`<repo>` uses the hyphenated short repository name, such as
`qiskit-machine-learning`, `qiskit-nature`, or `qiskit-optimization`. Tool
scripts discover samples recursively from `benchmark/dataset/samples/`, while
commands may still receive the samples root directory.

## Construction principles

- For the four-repository extension, select samples from `benchmark/dataset/repo_selection/issue_pr_screening_20260930/review_candidates.csv` in order,
  using rows marked `keep=yes`.
- A sample must come from a clear feature or behavior request, and the PR must
  directly resolve that request.
- The current benchmark dataset keeps only Python samples. If a candidate's
  main validation path relies only on `testscpp/`, C++ executable tests, or
  another non-Python primary test entry point, skip it and record the reason in
  the CSV.
- Test scope should be centered on the target feature. Do not run full-repo
  tests or cross-directory integration tests by default.
- Each sample must receive an independent blind `quantum_depth` annotation
  before inspecting any agent or model evaluation results. `quantum_depth`
  measures the quantum specificity of the task itself and must not be inferred
  from whether models solve it.
- Sample construction must explicitly determine and record the file-level
  `golden_patch` scope. This scope should satisfy: modifying only these files
  would, in principle, be sufficient to pass all fail-pass and pass-pass tests.
  Do not treat the entire PR diff as one-shot or retrieval context.
- Prefer `linux/amd64` as the fixed platform to avoid Apple Silicon local
  environment effects on image architecture.
- Install dependencies during Docker build. During Docker run, only switch
  commits and execute tests.
- Base dependency installation on the sample commit's project metadata, CI,
  test dependency files, and optional dependency declarations.
- Maintain `sample.json` manually. Generate
  `benchmark/dataset/samples/index.json` with the update script.

## Review the issue and pull request

Read `sample_id`, repository, issue, PR, and candidate test paths from the CSV.
Candidate test paths are only hints; the final test scope must be confirmed
from the PR diff and patched version.

During review, confirm that:

- The issue is a clear feature or behavior request.
- The issue itself is quantum-related, such as quantum algorithms, quantum
  optimization, quantum machine learning, quantum chemistry, quantum
  information modeling, quantum operators, circuits, states, measurement, or a
  primitive/backend/sampler/estimator execution path. If it is only ordinary
  engineering, a generic parameter addition, parameter-order adjustment,
  renaming, documentation/API convenience, or non-quantum wrapper cleanup, do
  not proceed even if the PR has tests.
- The PR directly resolves the issue.
- The PR's added or modified tests actually cover the target feature.
- The PR's code and test changes can form a stable fail-to-pass sample.
- The sample's main validation entry point is Python tests. If the candidate
  only provides C++ or `testscpp` coverage and has no suitable Python fail-pass
  path, skip the sample.

## Prepare an executable task

1. [Annotate quantum specificity](quantum_specificity.md) before inspecting agent outcomes.
2. [Select feature and regression tests](test_selection.md) and [identify the implementation files](task_specification.md#reference-patch-scope).
3. [Prepare the environment](environment.md) and [write the task specification](task_specification.md).
4. [Build the evaluator image](evaluation_images.md#build-order) and validate the task below.

## Validate the task and update the index

Run the commands from the repository root. Replace `<sample_id>` with the task ID and use the platform recorded in the task index. The example uses `linux/amd64`.

After official evaluator image hydration completes, run four validation
commands for each sample:

```bash
docker run --platform linux/amd64 --rm --network none -e GIT_NO_LAZY_FETCH=1 "benchmark-evaluation:<sample_id>" patched fail-pass
docker run --platform linux/amd64 --rm --network none -e GIT_NO_LAZY_FETCH=1 "benchmark-evaluation:<sample_id>" patched pass-pass
docker run --platform linux/amd64 --rm --network none -e GIT_NO_LAZY_FETCH=1 "benchmark-evaluation:<sample_id>" base fail-pass
docker run --platform linux/amd64 --rm --network none -e GIT_NO_LAZY_FETCH=1 "benchmark-evaluation:<sample_id>" base pass-pass
```

Expected results:

- `patched fail-pass` passes.
- `patched pass-pass` passes, or pass-pass is empty.
- For a `fail_to_pass` sample, `base fail-pass` fails and the failure reason
  stably reflects a target-feature defect. If it is not the most direct
  capability gap, it must still be explainable as part of the same functional
  path as the target requirement.
- For a `fail_to_pass` sample, every selected selector in `base fail-pass` must
  fail. Do not allow a situation where the whole command fails but some
  fail-pass selectors pass on base. If this happens, remove selectors that pass
  on base, narrow task/interface/golden_patch scope, and rerun stability and
  official validation.
- `base pass-pass` passes, or pass-pass is empty.

`base fail-pass` may cover patched test files to prove that old code does not
satisfy the new requirement. `base pass-pass` does not cover patched test files;
it runs only the same pass-pass tests that natively exist on base.

During validation, record wall time for each command in the corresponding
`validation.*.*.duration_seconds`. Each validation command has an independent
cost limit:

`patched fail-pass`, `base fail-pass`, `patched pass-pass`, and
`base pass-pass` should each stay under 120 seconds. If any command exceeds the
threshold, mark the sample as too costly and exclude it from the current
benchmark dataset unless the user explicitly decides to keep it. If pass-pass
tests time out, are clearly too long, or the candidate set is expected to take
minutes, narrow by relevance and cost from low to high: keep stable cases from
the same module/class/API, exclude the most expensive, least relevant, external
resource-dependent, or environment-sensitive cases, and exclude the sample only
when compliant narrowing cannot resolve the issue. Do not stop expanding just
because the pass-pass count is "already small"; stop when tests are stable,
nearby, relevant, and acceptable in per-sample cost.

After validation, backfill:

- `instance.status`
- `runtime.docker.build_success`
- `runtime.docker.image`
- `runtime.docker.image_id`
- `runtime.docker.image_size`
- `runtime.environment`
- `validation.*`

`image_id` comes from the final sample image, not the repo-base image. Local
`sample.json` is the authority for `image_id`; do not rebuild only to write the
new `image_id` back into `/benchmark/sample.json` inside the image.

Update the index after adding or modifying samples:

```bash
python benchmark/dataset/scripts/update_sample_index.py
```

`index.json` keeps the stable numeric `id` (1–119, excluding retired IDs 117 and 119), `sample_id`,
`sample_path`, and Docker metadata. The same `id` is stored in each
`sample.json` under `instance.id` and is used in task-level analysis figures. The active release contains 117 tasks; do not renumber retained IDs.

## Templates

Template locations:

- `benchmark/dataset/templates/Dockerfile.template`
- `benchmark/dataset/templates/Dockerfile.repo-base.template`
- `benchmark/dataset/templates/Dockerfile.from-repo-base.template`
- `benchmark/dataset/templates/run.sh.template`
- `benchmark/dataset/templates/sample.json.template`

Ordinary samples use `Dockerfile.repo-base.template`,
`Dockerfile.from-repo-base.template`, `run.sh.template`, and
`sample.json.template` by default. The single-file `Dockerfile.template` is only
a fallback for legacy samples or special environments.

Templates provide only a shared skeleton and do not automatically infer the
environment. After copying a template, manually replace sample ID, repository,
issue, PR, commits, test files, system packages, install commands, task fields,
and runtime/validation records.
