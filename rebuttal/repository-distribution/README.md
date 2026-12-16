# Languages, frameworks, and repositories

Python is the primary language of all 11 repositories. All 394 implementation files listed in the reference patch metadata are Python files, counting each path once per task. The five Qiskit repositories account for 87 of 117 tasks (74.4%).

| Framework or library | Repository | Primary language | Tasks | Share of tasks |
| --- | --- | --- | ---: | ---: |
| Qiskit | `qiskit-community/qiskit-nature` | Python | 49 | 41.9% |
| Qiskit | `qiskit-community/qiskit-machine-learning` | Python | 24 | 20.5% |
| Qiskit | `qiskit-community/qiskit-optimization` | Python | 10 | 8.5% |
| Qiskit | `qiskit-community/qiskit-finance` | Python | 2 | 1.7% |
| Qiskit | `Qiskit/qiskit-addon-sqd` | Python | 2 | 1.7% |
| OpenFermion | `quantumlib/OpenFermion` | Python | 12 | 10.3% |
| PennyLane | `PennyLaneAI/pennylane` | Python | 7 | 6.0% |
| OpenQAOA | `entropicalabs/openqaoa` | Python | 3 | 2.6% |
| sQUlearn | `sQUlearn/squlearn` | Python | 3 | 2.6% |
| Tequila | `tequilahub/tequila` | Python | 3 | 2.6% |
| Tangelo | `sandbox-quantum/Tangelo` | Python | 2 | 1.7% |
| **Total** | **11 repositories** | **Python** | **117** | **100%** |

We group tasks by the framework or library maintained in their source repository. Each task counts once, even when it uses additional libraries. Percentages are rounded independently.

Repository names and task counts follow the [released task index](../../benchmark/dataset/samples/index.json). Primary languages come from the [September 2026 GitHub snapshot](../../benchmark/dataset/repo_selection/snapshots/2026-09-30.json). Implementation file counts use `golden_patch.oracle_files` in each task’s `sample.json`. A path shared by two tasks counts once for each task.
