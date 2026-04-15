# Hardware Execution Notes

## Backend Selection

The script uses `QiskitRuntimeService` and, by default, asks for the least-busy operational hardware backend with at least 2 qubits. That keeps the code portable across devices while still running on a real QPU.

You can pin a backend explicitly:

```bash
python chsh_witness.py --backend ibm_fez
```

## Repeated-run proof mode

For strict metric-only proof, run repeated hardware jobs:

```bash
python chsh_witness.py --mode hardware --repetitions 3 --instance open-instance
```

The output JSON contains `run_summaries` (per-job results), run mean, run standard deviation, and `witness_ci95`.
Success is defined unambiguously as:

- `abs(witness) > 2.0`

and reported as `strict_success_rate` and `success_count`.

## Why Transpilation Is Required

Modern IBM Runtime primitives only accept circuits and observables that match the target hardware instruction set architecture.

That means two things must be transformed:

1. The logical circuit must be transpiled to the backend basis gates and connectivity.
2. The observable must be updated to the transpiled circuit layout.

This repo handles both:

- `generate_preset_pass_manager(...)`
- `observable.apply_layout(isa_circuit.layout)`

Without that second step, the observable would refer to the wrong physical qubits after transpilation.

## Why The Transpiled Circuit Remains Small

The logical circuit is already minimal:

- one Hadamard
- one entangling gate
- one basis-setting rotation

On a good backend choice, the transpiler can keep depth low. The checked-in sample run transpiled to depth `8` with a single two-qubit gate.

## Interpreting Noise

The ideal witness is `2.828427...`, but hardware will return something lower because of:

- state preparation and measurement error
- coherent over-rotation
- two-qubit gate infidelity
- decoherence during execution

That does not weaken the demo. The scientific threshold is the classical bound `2`. If `|S2|` is clearly above `2` in the mean proof output, the experiment still demonstrates non-classical correlations.

## Good Talking Points

If you want to present this repo as evidence of strong quantum engineering judgment, the strongest points are:

- You used `EstimatorV2` because the task is expectation estimation, not sampling.
- You handled layout-aware observables correctly after transpilation.
- You used an explicit, strict metric-only success criterion (`|S2| > 2`) and repeated-run proof aggregation.
- You kept the experiment scientifically interpretable instead of only visually interesting.
