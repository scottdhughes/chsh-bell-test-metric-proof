# CHSH Bell Test on IBM Quantum Hardware

![Repository preview](assets/repo_preview.png)

This repository demonstrates a clean, reproducible CHSH Bell-inequality witness using Qiskit and IBM Quantum Runtime. It prepares a Bell pair, rotates one qubit by `pi/4`, transpiles the circuit to a real IBM backend, and estimates the witness

`S2 = <ZZ> + <ZX> - <XZ> + <XX>`

On an ideal Bell state, `|S2| = 2 * sqrt(2) ~= 2.828`, which exceeds the classical CHSH bound of `2`. That is the entire point of the experiment: a compact circuit whose measured correlations cannot be explained by local hidden-variable models.

## Why This Repo Is Worth Showing

- It is not a toy "hello world" circuit. The result has a clear physics interpretation.
- It uses the modern Qiskit Runtime flow: backend selection, preset pass managers, layout-aware observables, and `EstimatorV2`.
- It separates logical circuit design from hardware execution constraints.
- It includes both an ideal local check and a hardware path you can rerun.

## Current Hardware Result

The checked-in sample run was executed on IBM Quantum hardware and produced a witness above the classical bound:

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

## Repository Layout

```text
.
├── README.md
├── LICENSE
├── requirements.txt
├── chsh_witness.py
├── assets/
│   ├── chsh_circuit.png
│   ├── chsh_isa_circuit.png
│   ├── repo_preview.html
│   └── repo_preview.png
├── docs/
│   ├── chsh_theory.md
│   └── hardware_execution.md
└── results/
    └── chsh_witness_result.json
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

Run on IBM Quantum hardware:

```bash
python chsh_witness.py --mode hardware --instance open-instance
```

By default, the script writes:

- `results/chsh_witness_local.json` in local mode
- `results/chsh_witness_result.json` in hardware mode
- `assets/chsh_circuit.png`
- `assets/chsh_isa_circuit.png` when hardware transpilation is available
- `assets/repo_preview.png` as a GitHub/social preview image

## What The Script Does

1. Builds a 2-qubit Bell-state circuit.
2. Applies `RY(pi/4)` to align the witness with the maximal CHSH violation.
3. Computes the ideal witness locally.
4. Selects a real IBM backend or uses the one you specify.
5. Transpiles the circuit into the backend instruction set architecture.
6. Applies the transpiled layout to the observable.
7. Runs `EstimatorV2` and records the measured witness and standard deviation.

## What To Say About The Result

The strongest one-line interpretation is:

> This circuit measured a CHSH witness above the classical limit on real IBM hardware, which is direct evidence of non-classical correlations from entanglement.

If you want to be more precise:

- Classical local hidden-variable models satisfy `|S| <= 2`.
- Quantum mechanics allows `|S| <= 2 * sqrt(2)`.
- This repo measured a value clearly above `2`, with a small reported standard deviation.

## Notes on Reproducibility

- Hardware queue time varies. The circuit itself is shallow; wall-clock runtime depends on backend availability.
- The exact witness value will move from run to run because of calibration drift and noise.
- The ideal value should stay at `2.828427...`.

## Further Reading

- [CHSH theory notes](docs/chsh_theory.md)
- [Hardware execution notes](docs/hardware_execution.md)
- IBM Quantum CHSH tutorial: <https://qiskit.qotlabs.org/docs/tutorials/chsh-inequality>
