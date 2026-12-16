# Task environments

[Dataset guide](../README.md) · [Build evaluation images](evaluation_images.md) · [Templates](../templates/)

Run commands from the repository root. Follow each task's recorded platform and dependency pins.

## Prepare the environment

Default environment:

- Docker platform: `linux/amd64`
- Base image: Prefer a Debian/glibc family consistent with existing samples,
  explicitly pinned to a stable OS tag such as `python:<version>-slim-trixie`,
  or an equivalent base image already used by the repository family. Do not
  rely only on drifting tags such as `python:<version>-slim`, unless the
  maintained sample family explicitly still uses that floating tag as its
  consistency baseline.
- Python version: Prefer the sample commit's CI and project metadata; use
  `3.10` when there is no special constraint.

When choosing the base image, first inspect `Dockerfile.repo-base` for nearby
repositories or the same technology stack in the current dataset. New samples
should keep OS, glibc version, CPU architecture, and system package sources as
consistent as possible with existing images. If a deviation is required, explain
it in `runtime.environment` and CSV notes. After build, verify OS/glibc with
`/etc/os-release` and `ldd --version`, and record key versions in
`sample.json` to avoid future Docker tag drift.

Dependency installation commands must be based on the sample commit's project
configuration, not the current main branch. Check these first:

- `.github/workflows/*.yml`
- `.github/actions/*/action.yml`
- `pyproject.toml`
- `setup.py`
- `setup.cfg`
- `requirements*.txt`
- `constraints.txt`
- `tox.ini`
- `noxfile.py`

If the sample commit uses floating dependencies or upstream source dependencies
such as unpinned `git+https://...`, `main`, `master`, nightly, or dev channels,
convert them to reproducible fixed points for benchmark construction. By
default, use the PR head commit time as an anchor and pin to the latest mainline
commit in the upstream dependency repository before that time. If that
historical commit cannot install because of modern build-tool drift, first try
to restore period-appropriate build constraints such as older Cython,
setuptools, pip, or disabled build isolation, rather than using a non-equivalent
release dependency. Record this judgment and pinning in
`runtime.environment.extra_test_dependencies` or CSV notes.

Compare dependency entry files between base and patched commits. If dependency
entry files are unchanged and one image can run both base and patched, set
`shared_between_base_and_patched = true`. If dependency entries changed, or
validation shows one environment cannot support both sides, split environments
or record extra constraints.

## Image layers

Ordinary samples use two image layers:

- `benchmark-base:<sample_id>`: installs system dependencies, clones the
  repository, and installs Python dependencies and the editable package.
- `benchmark-<sample_id>:latest`: derives from repo-base, sets sample metadata
  and test paths, and copies `sample.json` and `run.sh`.

`Dockerfile.repo-base` uses the patched commit as the dependency-installation
baseline; `run.sh` checks out the base commit when running base. To save disk
space, the repo-base layer may use partial clone, for example
`git clone --filter=blob:none`, but it should be treated only as the dependency
environment base, not as the complete offline evaluation entry point. Batch
evaluators run with `--network none` by default and disallow lazy fetches, so
the official evaluator image `benchmark-evaluation:<sample_id>` must hydrate
the Git objects needed for both base and patched checkouts during build or
hydration. The agent-base image hydrates only objects required for the base
checkout and then rebuilds a single-commit shallow repository.

If a sample's thin `Dockerfile` installs required test dependencies beyond its
repo-base image, set `runtime.docker.evaluation_source_image` to that sample
image before evaluator hydration. This preserves those dependencies in the
offline evaluator image without changing other samples' environments. Verify
required imports inside the final evaluator image; a skipped required selector
does not count as a passing test.

Historical PennyLane releases register even `default.qubit` through setuptools
entry points. Their legacy editable install keeps those entry points in
`PennyLane.egg-info` under the checkout, which `git clean -fdx` removes during
evaluator hydration or agent-base construction. For a sample where this is
verified, set `runtime.environment.repair_plugin_entry_points_after_clean` to
`true`. The two image builders then install a local wheel without dependencies
or network access **after** their final checkout cleanup, keep
`PYTHONPATH=/workspace/repo` so tests and agents import the mutable checkout,
and check that `qml.device("default.qubit", wires=1)` still works after another
cleanup. In the agent image, this step must run from the base-only checkout to
preserve the anti-leak boundary. Leave the flag absent for other samples.

The recorded audit covers seven PennyLane evaluation images:

| Sample IDs | Observation | Benchmark impact |
| --- | --- | --- |
| 13, 19 | `git clean -fdx` removes the editable install's entry-point metadata; `default.qubit` is undiscoverable. | Selected tests produced infrastructure errors. Rebuilt evaluation and agent images with the scoped repair and reevaluated all recorded agent patches. |
| 14, 15 | A standalone `default.qubit` smoke call requires the optional `pennylane-lightning` package, which is absent. | The selected patched F2P and P2P tests all pass in the existing images (8/8 and 9/9, respectively). No image change was made. |
| 16, 17, 18 | The standalone `default.qubit` smoke call succeeds. | No repair needed. |

The optional dependency observation for IDs 14 and 15 is separate from the
missing entry-point defect in IDs 13 and 19. Revisit it only if future selected
tests or agent evaluations exercise that device path.

Keep BuildKit enabled during build and use a pip cache mount:

```dockerfile
RUN --mount=type=cache,id=quanbench-pip,target=/root/.cache/pip \
    ...
```

## Build commands

```bash
docker build --platform linux/amd64 \
  -f benchmark/dataset/samples/<repo>/<sample_id>/Dockerfile.repo-base \
  -t benchmark-base:<sample_id> \
  benchmark/dataset/samples/<repo>/<sample_id>

docker build --platform linux/amd64 \
  -f benchmark/dataset/samples/<repo>/<sample_id>/Dockerfile \
  -t benchmark-<sample_id>:latest \
  benchmark/dataset/samples/<repo>/<sample_id>
```

When multiple samples come from the same repository and have identical Python
versions, system packages, and dependency constraints, reuse the repo-base
design and Docker layers. Each sample still keeps its own sample directory and
final image. The final sample image contains the full repo-base environment and
source, but Docker storage reuses lower layers instead of duplicating the full
dependency environment for every thin sample image.

## Applying patches in `run.sh`

```bash
if [ -n "${MODEL_PATCH_FILE:-}" ]; then
  if [ -s "${MODEL_PATCH_FILE}" ]; then
    if git apply --whitespace=nowarn "${MODEL_PATCH_FILE}" \
      || git apply --ignore-whitespace --whitespace=nowarn "${MODEL_PATCH_FILE}"; then
      echo "Patch applied: true"
    else
      echo "Patch applied: false (git apply failed)." >&2
      exit 21
    fi
  else
    echo "Patch applied: false (empty model patch)." >&2
    exit 20
  fi
fi

if [ "${PREP_ONLY:-0}" = "1" ]; then
  exit 0
fi
```

Samples should stay compatible with this protocol whenever possible.

## OpenFermion construction notes

Inspect the requested feature, exact PR patch, tests, dependency declarations, and
recorded sample environment before selecting selectors or an interpreter. Historical
OpenFermion revisions may be incompatible with modern NumPy, SciPy, TensorFlow, or
packaging defaults; use each retained sample's dependency pins and Dockerfiles as
evidence of its validated environment. An optional dependency may be omitted only
when the selected implementation and tests do not require it.

Review tests at selector level. Accept base failures caused by the missing target
feature, including its absence at import, only when they genuinely correspond to
the selected assertion path. Empty P2P is permissible when no relevant regression
selector is available; it must not be filled with unrelated tests. Randomized
parameter IDs can change pytest nodeids, so record and verify the exact selectors.
Keep the reference patch limited to the task implementation and documented files.

Prefer preparing the repository base from the patched revision so dependencies
and test files are available, then restore the base implementation for agent input.
Preserve historical Debian source compatibility adjustments where the Dockerfile
requires them. Some old packages need `setup.py develop` rather than a modern
editable-build backend. Retain the shared `run.sh` protocol and verify every sample
in its own container. Per-sample metadata and saved validation results are the
authority for exact versions, selectors, platforms, and failure expectations.

## Docker cleanup

Check local Docker state:

```bash
docker images
docker system df
```

A standardized sample set usually has three image types:
`benchmark-base:<sample_id>`, `benchmark-<sample_id>:latest`, and
`benchmark-evaluation:<sample_id>`. `benchmark-<sample_id>:latest` is the thin
sample/source image, while `benchmark-evaluation:<sample_id>` is the official
offline entry point for batch evaluation.

If disk space is low or failed builds produced intermediate layers, first clean
unused BuildKit cache and dangling images:

```bash
docker builder prune -f
docker image prune -f
```

Delete only tagged images that are clearly obsolete or not part of the current
sample set. Keep `benchmark-base:<sample_id>` for current samples; otherwise,
the next thin sample image build loses the cache benefit.
