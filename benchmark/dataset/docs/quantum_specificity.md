# Quantum specificity

[Dataset guide](../README.md) · [Task index](../samples/index.json)

## Annotation objective

How much quantum-domain reasoning does the requested feature require? Assign one label to each task before examining agent submissions, failure logs, or resolution rates. All tasks concern quantum software. The label describes the knowledge needed to implement and judge the requested behavior.

## Classification criteria

| Label | Decision rule |
| --- | --- |
| **Medium** | Existing quantum operations can be used as black boxes. The main work concerns software integration, data handling, or classical computation. |
| **Strong** | Correctness depends on applying a specific quantum, physical, or quantum-chemical rule. Examples include preserving fermionic signs and mapping qubits to matrix indices. |

Ask what determines the expected behavior. A task that passes parameters to an existing circuit can be medium. A task that must reproduce the circuit's action in another representation is strong when the implementation must preserve the underlying quantum transformation.

## Representative examples

| Task | Label | Reason |
| --- | --- | --- |
| [#13 · PennyLane](../samples/pennylane/pennylane_166_588/sample.json) | Medium | Wrapping a QNode for PyTorch training requires passing parameters through a neural network interface. The QNode performs the quantum computation. |
| [#108 · Tequila](../samples/tequila/tequila_403_407/sample.json) | Strong | Converting a circuit to a unitary matrix requires assigning qubits to the correct basis positions so the matrix represents the same transformation. |
| [#46 · Qiskit Nature](../samples/qiskit-nature/qiskit_nature_1257_1270/sample.json) | Strong | Simplifying Majorana products requires the correct sign when two distinct operators exchange positions. |

## Annotation procedure

1. Read the issue, pull request discussion, and the task's problem statement, requirements, and interface.
2. Inspect the implementation changes and the files listed in `golden_patch.oracle_files`. Check the behavior required by the [fail-to-pass assertions](test_selection.md).
3. Identify the rule needed to meet the requirement. Assign the label independently of agent performance. A quantum term in the API name alone does not determine the label.
4. Record `quantum_depth` and a one-sentence `quantum_depth_rationale` in the `metadata` field of [sample.json](task_specification.md#metadata-field). Use lowercase `medium` or `strong`.

The recorded labels cover 68 medium and 49 strong tasks. These task-level labels differ from [RQ3 annotations](../../../rq/rq3/README.md), which describe the individual requirements checked by tests.
