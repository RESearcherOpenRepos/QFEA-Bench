# QFEA-Bench dataset

The [task index](samples/index.json) lists **117 tasks from 11 quantum software repositories**. Each task pairs a feature request with a reference implementation, executable tests, and a Docker environment.

[Quantum specificity criteria](docs/quantum_specificity.md) · [Example task](samples/tequila/tequila_403_407/sample.json) · [Review guide](../../docs/README.md) · [Research results](../../rq/README.md)

## Construction workflow

| Stage | What to inspect |
| --- | --- |
| 1. Select repositories | [Search criteria and repository screening](repo_selection/README.md) |
| 2. Find issue–PR pairs | [Candidate links and screening records](repo_selection/issue_pr_screening_20260930/README.md) |
| 3. Validate feature requests | [Issue and PR review](docs/construction.md#review-the-issue-and-pull-request) and [construction exclusions](audits/construction_exclusions/README.md) |
| 4. Prepare environments | [Dependencies and Dockerfiles](docs/environment.md) and [image builds](docs/evaluation_images.md) |
| 5. Select executable tests | [Feature and regression tests](docs/test_selection.md) and [offline validation](docs/construction.md#validate-the-task-and-update-the-index) |
| 6. Specify tasks | [Agent instructions and reference patch scope](docs/task_specification.md) |

For a complete walkthrough, see [Task construction](docs/construction.md). For the final set of tasks, use the index above. The [scope review](../../rq/rq1/results/cohort_revision_20261002/README.md) explains the gaps in the task IDs.

<a id="2-annotate-quantum-domain-reasoning-depth"></a>

## Annotation criteria

The [quantum specificity guide](docs/quantum_specificity.md) explains how to distinguish **medium** from **strong** tasks using the feature request, reference implementation, and test assertions. It includes examples from PennyLane, Tequila, and Qiskit Nature.

For the properties checked by individual tests, see the [RQ3 annotation protocol](../../rq/rq3/README.md).

## Task structure

Each directory under `samples/<repo>/<sample_id>/` contains the following files.

| File | Purpose |
| --- | --- |
| `sample.json` | Task specification, source revisions, labels, and validation results |
| `Dockerfile.repo-base` | Repository dependencies and build environment |
| `Dockerfile` | Task-specific image configuration |
| `run.sh` | Checkout, patch application, and test execution |

[Trace an example](../../docs/README.md#4-inspect-a-task-or-failure) from the task specification to its evaluation records.

## Reproduction

- [Verify the released results](../../docs/README.md#1-check-the-cohort-and-preserved-evidence) with Python 3.10 or newer, without Docker or model calls.
- [Set up new experiments](../../docs/README.md#setup-for-new-experiments) to run agents on the benchmark.

### Evaluation image workflow

Follow the [image build order](docs/evaluation_images.md#build-order) and [offline checks](docs/evaluation_images.md#check-images). Use the platform recorded for each sample.

## Directory structure

| Directory | Contents |
| --- | --- |
| [samples/](samples/) | Task specifications and build contexts |
| [repo_selection/](repo_selection/) | Search snapshots and screening decisions |
| [audits/](audits/) | Construction exclusions and patch statistics |
| [docs/](docs/) | Detailed construction and evaluation guides |
| [scripts/](scripts/README.md) | Dataset and image utilities |
| [templates/](templates/) | Starting files for new tasks |
