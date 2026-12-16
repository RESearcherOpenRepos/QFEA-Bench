# Evaluation images

[Dataset guide](../README.md) · [Environment setup](environment.md) · [Experiment setup](../../../docs/README.md#setup-for-new-experiments)

Run commands from the repository root. Mini-SWE-Agent and OpenHands use runtime images. [AutoCodeRover](../../evaluation/autocoderover/README.md#runtime-shape) copies the repository from the dataset image into a local worktree. Commands for the legacy Trae-agent adapter are optional.

## Image hierarchy

Each sample is identified by `sample_id` across the image hierarchy:

```text
benchmark-base:<sample_id>
        |-- benchmark-evaluation:<sample_id>
        `-- benchmark-agent-base:<sample_id>
                |-- benchmark-minisweagent-<sample_id>:latest
                |-- benchmark-openhands-<sample_id>:latest
                `-- benchmark-traeagent-<sample_id>:latest
```

Layer responsibilities:

- `benchmark-base:<sample_id>`: shared sample base layer containing system
  dependencies, Python dependencies, and the source-repository environment.
- `benchmark-evaluation:<sample_id>`: evaluation-only image. It contains
  `/benchmark/sample.json` and `/benchmark/run.sh`, and hydrates the Git
  objects required for both base and patched checkouts.
- `benchmark-agent-base:<sample_id>`: shared safe agent base. It retains only
  the base checkout and removes patch-related information and evaluator
  metadata to avoid answer leakage.
- `benchmark-minisweagent-<sample_id>:latest`: mini-SWE-agent runtime image.
- `benchmark-openhands-<sample_id>:latest`: OpenHands runtime image.
- `benchmark-traeagent-<sample_id>:latest`: Trae-agent runtime image.

Core principles:

- The evaluator may contain objects needed by both base and patched checkouts;
  agent images may only expose the base checkout.
- Agent outputs are decoupled from evaluator images. If only evaluator images
  are rebuilt, existing agent outputs can be reused.
- Agent-specific images can be built locally. Registry tags are an optional cache;
  complete availability for all 117 active tasks is not asserted. Trae-agent is
  a legacy adapter outside the three-agent FSE experiment.

## Build order

### 1. Build the base image

If `benchmark-base:<sample_id>` is missing locally, build it from the sample
Dockerfile first:

```bash
./.venv/bin/python benchmark/dataset/scripts/build_base_images.py \
  --missing-only
```

### 2. Build the evaluator image

Build `benchmark-evaluation:<sample_id>`:

```bash
./.venv/bin/python benchmark/dataset/scripts/build_evaluation_images.py
```

This derives the evaluator from `benchmark-base:<sample_id>` and hydrates the
base and patched Git objects needed for offline evaluation.

### 3. Build the agent base

If the shared safe agent base is missing locally:

```bash
./.venv/bin/python benchmark/dataset/scripts/build_agent_base_images.py
```

This derives `benchmark-agent-base:<sample_id>` from
`benchmark-base:<sample_id>` and applies base-only leakage-prevention trimming.

### 4. Build the agent runtime

mini-SWE-agent:

```bash
./.venv/bin/python benchmark/dataset/scripts/build_minisweagent_images.py \
  --skip-existing
```

OpenHands:

```bash
./.venv/bin/python benchmark/dataset/scripts/build_openhands_images.py \
  --current-only \
  --jobs 1
```

Trae-agent (legacy only):

```bash
./.venv/bin/python benchmark/dataset/scripts/build_traeagent_images.py \
  --skip-existing
```

## Optional registry cache

If the corresponding cached tags are available, pull shared agent-base images
and retag them. Build missing tags locally using the sample build contexts.
Set `IMAGE_REPOSITORY` to the registry repository that holds your cached tags.

```bash
./.venv/bin/python benchmark/dataset/scripts/pull_published_images.py \
  --repo "${IMAGE_REPOSITORY:?Set IMAGE_REPOSITORY first}" \
  --kind agent-base \
  --missing-only
```

```bash
./.venv/bin/python benchmark/dataset/scripts/retag_published_images.py \
  --repo "${IMAGE_REPOSITORY:?Set IMAGE_REPOSITORY first}" \
  --kind agent-base \
  --missing-only
```

Build any missing runtime images using [step 4](#4-build-the-agent-runtime).

## Check images

Check whether the Mini-SWE-Agent and OpenHands images exist and can start.

```bash
./.venv/bin/python benchmark/dataset/scripts/check_agent_images.py \
  --workers 4
```

Only check whether Docker tags exist, without starting containers:

```bash
./.venv/bin/python benchmark/dataset/scripts/check_agent_images.py \
  --inspect-only
```

Check whether evaluators can check out base and patched commits offline:

```bash
./.venv/bin/python benchmark/dataset/scripts/maintenance/check_evaluator_images_offline.py
```

## Evaluation

The evaluation script uses `benchmark-evaluation:<sample_id>` and consumes
agent-generated `preds.jsonl`:

```bash
./.venv/bin/python benchmark/evaluation/scripts/evaluate_agent_preds.py \
  benchmark/evaluation/minisweagent/runs/deepseek_v4_flash_YYYYMMDD/preds.jsonl \
  --output benchmark/evaluation/minisweagent/results/results_deepseek_v4_flash_YYYYMMDD.json \
  --workers 8 \
  --stable-runs 3 \
  --timeout 600
```

If only evaluator images are rebuilt or repaired, existing agent outputs can be
reused; rerun evaluation only.

## Progress files

Image build and check scripts write runtime state to the following files by
default:

```text
benchmark/dataset/build_logs/image_rebuild_progress.json
benchmark/dataset/build_logs/*.jsonl
```

These are runtime progress records. They do not replace `sample.json` or
`benchmark/dataset/samples/index.json`.

## Agent evaluation isolation

During agent execution, only the base checkout and task specification are
exposed. `instances.secure.jsonl` is the sole official evaluation instance
entry. Its `problem_statement` is generated from `task.problem_statement`,
`task.requirements`, and `task.interface`, and contains no `validation`,
fail-pass paths, pass-pass paths, or patched test content.

The image tooling supports the following tags, including the legacy Trae-agent tag:

- `benchmark-evaluation:<sample_id>`: eval image, used only by the evaluator.
- `benchmark-agent-base:<sample_id>`: shared safe agent base containing only the
  base checkout and a leakage-trimmed single-commit shallow repository.
- `benchmark-minisweagent-<sample_id>:latest`: mini-SWE-agent image, inheriting
  `benchmark-agent-base:<sample_id>` and adding the mini-SWE-agent runtime.
- `benchmark-openhands-<sample_id>:latest`: OpenHands image, inheriting
  `benchmark-agent-base:<sample_id>` and adding the OpenHands agent-server
  layer.
- `benchmark-traeagent-<sample_id>:latest`: Trae-agent image, defaulting to an
  independent tag pointing to `benchmark-agent-base:<sample_id>`.

Leakage-prevention logic lives only in `benchmark-agent-base:<sample_id>`.
Runtime components used by all agent containers and independent of a specific
sample's dependencies, such as `swe-rex`, iptables, and common system/Python
tools required by agent containers, should preferably live in framework-specific
or shared runtime layers. Framework-specific images must not reintroduce
fail-pass/pass-pass injection, `sample.json` validation metadata, or
evaluator-only logic.

Agent adapter images derive from the final benchmark image, but must be trimmed
to a base-only runtime environment during build:

- Check out the sample `base_commit`.
- Rebuild a single-commit shallow repository from the base working tree and the
  original base commit object.
- Keep only the local branch pointing to `base_commit` and `.git/shallow`.
- Verify that the `patch` commit object can no longer be read with
  `git cat-file`.
- Delete `/benchmark` to avoid exposing validation, fail-pass, or pass-pass
  information through `/benchmark/sample.json`.

Models may search and run tests that natively exist in the base working tree;
this is normal repository exploration. Models must not see patched-only
fail-pass tests through Git history, reflog, the object database, `sample.json`,
or prompt metadata. Agent generation should use Docker `--network none` and
block common networking, dependency installation, and Git-query paths. Fail-pass
tests are injected only during evaluator execution to validate the submitted
`model_patch`.
