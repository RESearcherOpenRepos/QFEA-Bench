# Task specification

[Dataset guide](../README.md) · [Sample template](../templates/sample.json.template) · [Quantum specificity](quantum_specificity.md)

The agent receives the problem statement, requirements, and interface. Reference files and test selectors are evaluator metadata.

## Reference patch scope

In addition to test scope, determine the sample's `golden_patch` scope
separately. Here, `golden_patch` means the set of gold patch files that may be
used as oracle implementation context in one-shot or retrieval evaluation. It
is not "all files in the PR diff"; it is the file-level scope for which
modifying only those files would, in principle, be sufficient to pass all
fail-pass and pass-pass tests.

`golden_patch.oracle_files` records repository-relative file paths. By default,
derive it from files in the `base_commit..patch` diff that satisfy the rule
above. Therefore it must be a subset of PR-modified files. Use these rules:

- Keep source files that directly implement the target capability, expose the
  target capability, maintain related data structures, provide compatibility
  plumbing, or implement internal interfaces on the same functional path. If
  omitting a file would make the sample hard to solve under reasonable
  assumptions, include it.
- Exclude test files by default, including `test/`, `tests/`, `*_test.py`, and
  `test_*.py`.
- Exclude pure documentation and tutorial files by default, including `docs/`,
  `releasenotes/`, notebooks, markdown, rst, images, and other non-source
  assets.
- Exclude CI and repository metadata by default, such as workflows, issue
  templates, or action configs under `.github/`, unless the file itself is part
  of the requested implementation. Benchmark samples generally should not rely
  on these files to complete the core task.
- Include `__init__.py`, registries, factories, configuration mappings, schema,
  templates, or other non-test helper code whenever they are necessary
  implementation pieces for exposing or enabling the target capability.
- If a PR modifies implementation files and documentation/test files,
  `golden_patch` records only implementation-scope files, not tests or docs.
- If a file's inclusion in `golden_patch` is disputed, ask whether modifying
  only the current file list would still in principle be sufficient to pass the
  sample's fail-pass and pass-pass tests. Record the judgment in notes.

`golden_patch` has a different purpose from test scope:

- It supports one-shot oracle, retrieval, context pruning, and later data
  analysis.
- It is not directly exposed to task-based agent evaluation prompts.
- It does not replace `task.requirements`, `task.interface`, or
  `validation.*.*.file_list`.

## Write `sample.json`

`sample.json` is the detailed source of truth for a sample. Main fields:

- `instance`: sample identity, source links, and version anchors.
- `metadata`: benchmark-analysis metadata, such as blind `quantum_depth` and
  its rationale.
- `golden_patch`: file-level implementation scope for the gold patch.
- `task`: task description given to the model.
- `runtime.docker`: image identity and build status.
- `runtime.environment`: platform, Python version, environment sharing policy,
  and extra test dependencies.
- `validation`: base and patched fail-pass and pass-pass test results.

Fixed enums:

- `instance.status`: `pending`, `completed`
- `validation.classification`: `fail_to_pass`, `pass_to_pass`, `error`
- `validation.*.*.result`: `passed`, `failed`, `not_applicable`
- `metadata.quantum_depth`: `strong`, `medium`

Test selector lists are stored in `validation.*.*.file_list`; there is no
separate test-planning block. The historical field name remains `file_list`,
but new and migrated samples should interpret it as a list of case-level pytest
selectors. Each entry corresponds to an actual pytest item or test case, such
as `path/to/test.py::test_case`,
`path/to/test.py::TestClass::test_case`, or a parameterized nodeid.
`FAIL_PASS_TEST_PATHS` and `PASS_PASS_TEST_PATHS` in Dockerfile/run.sh likewise
store space-separated pytest selectors.

### `metadata` Field

`metadata.quantum_depth` records the sample's quantum-specificity strength and
must be blind-annotated according to the annotation section before evaluation
results are visible. `metadata.quantum_depth_rationale` is one short sentence
explaining why the sample is `strong` or `medium`. These fields support
benchmark data analysis only; they do not enter the agent prompt, are not used
for validation logic, and should not be modified based on model resolved
results.

### `golden_patch` Field

`golden_patch.oracle_files` records the file-level oracle implementation scope
using repository-relative paths maintained by hand. Its definition is: modifying
only this list of files would, in principle, be sufficient to make all fail-pass
and pass-pass tests pass. The list must be a subset of PR-modified files. By
default it excludes tests, tutorials, release notes, CI configuration, and other
non-source assets. Include a non-test file modified by the PR only when it is a
necessary implementation boundary for passing the sample. Later one-shot
oracle, BM25, context-length analysis, and retrieval experiments should prefer
this list instead of treating the entire PR diff as gold context again.

### `task` Field

The core external task description given to models consists of
`task.problem_statement`, `task.requirements`, and `task.interface`. Do not
expose test source. Put behavior locked by tests into `requirements`, and put
symbols locked by tests into `interface`.

`problem_statement` should be a cleaned issue description explaining existing
capability, the current gap, user pain, and the target outcome. It may name the
target capability, but should not expand into an acceptance checklist or include
file paths, function signatures, test details, or implementation steps.

`requirements` should be a flat list of observable behavior. It covers key
behavior expected by tests and the gold patch, such as public availability,
compatibility, error behavior, and input/output semantics. It should not include
file paths, full signatures, private methods, concrete patch hints, test
framework perspective, or benchmark-internal perspective.

`interface` is a structured list. It is an acceptance-entry specification, not a
complete API document. It records stable entries that the model must expose for
the feature to be reachable by user calls or fail-pass validation. Its purpose
is to reduce false positives: a model may implement similar behavior but fail
because entry names, constructor parameters, return types, calling patterns, or
public API shape do not match validation expectations. `interface` should not
fully reproduce every Python call touched by fail-pass tests, nor provide an
implementation path. After migrating to case-level fail-pass, `interface` must
be narrowed to selected cases; if a previously broad test scope covered an
entry that the new case-level fail-pass no longer covers, do not retain it
mechanically. Each entry contains:

- `Type`
- `Name`
- `Path`
- `Input`
- `Output`
- `Description`

Field rules:

- `Type` may only be `Function`, `Class`, or `Method`.
- `Name` is the exact symbol name; `Path` is the repository-relative path.
- Use an empty string for missing `Input` or `Output`.
- `Description` contains only the interface contract, not motivation, broad
  behavior, or implementation steps.
- Python constructor parameters go in the `Input` of the `Class` entry with a
  `constructor:` prefix.
- Constructor parameters should normally include only parameter names and
  necessary types. Include default values only when they affect tests,
  compatibility, or user-visible behavior.
- Do not list `Class.__init__` separately.
- Any stable entry directly called, monkeypatched, or exception-asserted by
  fail-pass must be written into `interface`. Such entries may include public
  APIs, private methods, internal helpers, framework hooks, or Python protocol
  methods; if fail-pass locks the entry as a validation entry point, list it.
- Judge remaining entries by task relevance. For a new core class, it may be
  appropriate to list its constructor, public methods, class methods, and
  factory methods to lock the acceptance API and reduce false positives. Do not
  mechanically list methods that are not fail-pass-locked and not core task
  APIs. Protocol capabilities such as `__len__`, `__iter__`, `__eq__`,
  `__matmul__`, `__xor__`, and `__pow__` can be described in the relevant class
  or method `Description`, for example "supports iteration" or "supports tensor
  and composition operators", if they are not listed separately.
- Ordinary package export files such as `__init__.py` are not separate
  interface entries by default.
