# Hardware Execution Notes

## Backend Selection

The script uses `QiskitRuntimeService` and, by default, asks for the least-busy operational hardware backend with at least 2 qubits. That keeps the code portable across devices while still running on a real QPU.

You can pin a backend explicitly:

```bash
python chsh_witness.py --backend ibm_fez
```

## Why Transpilation Is Required

Modern IBM Runtime primitives only accept circuits and observables that match the target hardware instruction set architecture.

That means two things must be transformed:

1. The logical circuit must be transpiled to the backend basis gates and connectivity.
2. The observable must be updated to the transpiled circuit layout.

This repo handles both:

- `generate_preset_pass_manager(...)`
- `observable.apply_layout(isa_circuit.layout)`

Without that second step, the observable would refer to the wrong physical qubits after transpilation.

## Why The Transpiled Circuit Still Looks Small

The logical circuit is already minimal:

- one Hadamard
- one entangling gate
- one basis-setting rotation

On a good backend choice, the transpiler can keep the depth low. The checked-in sample run transpiled to depth `8` with a single two-qubit gate.

## Interpreting Noise

The ideal witness is `2.828427...`, but hardware will return something lower because of:

- state preparation and measurement error
- coherent over-rotation
- two-qubit gate infidelity
- decoherence during execution

That does not weaken the demo. The interesting threshold is the classical bound at `2`. If the measured witness is clearly above `2`, then the experiment still demonstrates non-classical correlations.

## Good Talking Points

If you want to present this repo as evidence of strong quantum engineering judgment, the strongest points are:

- You used `EstimatorV2` because the task is expectation estimation, not sampling.
- You handled layout-aware observables correctly after transpilation.
- You chose a circuit whose physical meaning survives noise and still fits real hardware constraints.
- You kept the experiment scientifically interpretable instead of just visually interesting.
