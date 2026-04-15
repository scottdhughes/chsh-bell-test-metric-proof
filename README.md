# CHSH Bell Test on IBM Quantum Hardware

![Repository preview](assets/repo_preview.png)

This repository demonstrates a clean, reproducible CHSH Bell-inequality witness using Qiskit and IBM Quantum Runtime. It prepares a Bell pair, rotates one qubit by `pi/4`, transpiles the circuit to a real IBM backend, and estimates the witness

`S2 = <ZZ> + <ZX> - <XZ> + <XX>`

On an ideal Bell state, `|S2| = 2 * sqrt(2) ~= 2.828`, which exceeds the classical CHSH bound of `2`.

## Why this is a strong PQC showcase

- It is not a toy circuit: the result has a direct physics interpretation and a fixed target.
- It uses a modern Qiskit Runtime path (`EstimatorV2`) with hardware-aware transpilation.
- It keeps observable layout aligned to transpiled qubit mapping.
- It includes a strict single metric (`|S2| > 2`) and an optional repeated-run proof protocol with objective-only aggregation.

## Current Hardware Baseline (single run)

The checked-in sample run was executed on IBM Quantum hardware and produced:

| Field | Value |
| --- | --- |
| Backend | `ibm_fez` |
| Job ID | `d7fgsq56agrc738ilmng` |
| Ideal `S2` | `2.828427` |
| Measured `S2` | `2.745077 +/- 0.026753` |
| Classical bound | `2.000000` |
| Violation observed | `true` |
| Transpiled depth | `8` |
| Two-qubit gate count | `1` |

![Logical CHSH circuit](assets/chsh_circuit.png)
![ISA CHSH circuit](assets/chsh_isa_circuit.png)

## Strict success-on-metric-only proof run

For a showcase-level, unambiguous result, run three hardware jobs and aggregate only the scalar metric:

```bash
make hardware-repeat
```

This writes `results/chsh_witness_hardware_repeat.json` with:

- `run_count`: number of hardware runs executed
- `run_summaries`: per-run `job_id`, witness, and per-run uncertainty
- `witness` / `abs_witness`: mean over runs
- `witness_stddev_across_runs`: dispersion of raw witnesses across runs
- `witness_ci95`: 95% confidence interval for the run-mean
- `strict_success_rate`: fraction of runs with `|S2| > 2`
- `success_count`: number of runs meeting the strict success threshold

Pure metric success criterion is:

- **Success if** `abs_witness > 2.0` (strictly this metric only)
- **Proof artifact is valid if** success holds across enough independent runs for your target confidence (for example, `success_count == run_count` for a strong claim).

## Repository Layout

```text
.
├── README.md
├── LICENSE
├── requirements.txt
├── chsh_witness.py
├── Makefile
├── assets/
│   ├── chsh_circuit.png
│   ├── chsh_isa_circuit.png
│   ├── repo_preview.html
│   └── repo_preview.png
├── docs/
│   ├── chsh_theory.md
│   └── hardware_execution.md
└── results/
    ├── chsh_witness_result.json
    └── chsh_witness_hardware_repeat.json
```

## Quick Start

Create an environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Validate the witness locally with a statevector estimator:

```bash
python chsh_witness.py --mode local
```

Run one hardware job:

```bash
python chsh_witness.py --mode hardware --instance open-instance
```

Run a three-job strict metric proof:

```bash
python chsh_witness.py --mode hardware --repetitions 3 --instance open-instance --output results/chsh_witness_hardware_repeat.json
```

By default the script writes:

- `results/chsh_witness_local.json` in local mode
- `results/chsh_witness_result.json` in hardware mode
- `results/chsh_witness_hardware_repeat.json` for the repeat proof target
- `assets/chsh_circuit.png`
- `assets/chsh_isa_circuit.png` when hardware transpilation is available
- `assets/repo_preview.png` as a GitHub/social preview image

## What The Script Does

1. Builds a 2-qubit Bell-state circuit.
2. Applies `RY(pi/4)` to align the witness with the maximal CHSH violation.
3. Computes the ideal witness locally.
4. Selects a real IBM backend or uses the one you specify.
5. Transpiles the circuit into the backend instruction-set architecture.
6. Applies the transpiled layout to the observable.
7. Runs `EstimatorV2` and records either a single measurement or aggregated proof metrics.

## What To Say About The Result

A strong one-line summary for showcase:

> This circuit measures a CHSH witness above the classical limit on real IBM hardware; in strict metric mode, repeated runs provide explicit evidence of reproducible non-classical performance under a single, unambiguous success criterion.

## Notes on Reproducibility

- Hardware queue time varies. This circuit is shallow; wall-clock runtime depends on backend availability.
- Calibration drift shifts the measured value over time.
- The ideal value remains near `2.828427...` in simulation.

## Further Reading

- [CHSH theory notes](docs/chsh_theory.md)
- [Hardware execution notes](docs/hardware_execution.md)
- IBM Quantum CHSH tutorial: <https://qiskit.qotlabs.org/docs/tutorials/chsh-inequality>
