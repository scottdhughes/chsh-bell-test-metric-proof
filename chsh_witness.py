#!/usr/bin/env python3
"""Run a minimal CHSH Bell-inequality witness on IBM Quantum hardware.

This sample prepares a Bell pair, rotates one qubit by pi/4, and estimates the
CHSH S2 witness

    S2 = <ZZ> + <ZX> - <XZ> + <XX>

For an ideal circuit this reaches 2 * sqrt(2), which exceeds the classical
bound of 2 and demonstrates non-classical correlations from entanglement.
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, pstdev
from typing import Any

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import EstimatorV2 as Estimator
from qiskit_ibm_runtime import QiskitRuntimeService


THETA = math.pi / 4
CLASSICAL_BOUND = 2.0
QUANTUM_BOUND = 2.0 * math.sqrt(2.0)
WITNESS_LABEL = "S2"
WITNESS_OBSERVABLE = SparsePauliOp.from_list(
    [("ZZ", 1.0), ("ZX", 1.0), ("XZ", -1.0), ("XX", 1.0)]
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a minimal CHSH witness experiment on IBM Quantum."
    )
    parser.add_argument(
        "--mode",
        choices=("hardware", "local"),
        default="hardware",
        help="Execution target. Use local to validate the witness without IBM Runtime.",
    )
    parser.add_argument(
        "--instance",
        default="open-instance",
        help="IBM Quantum Runtime instance name to use.",
    )
    parser.add_argument(
        "--backend",
        default=None,
        help="Explicit backend name. Defaults to the least-busy hardware backend.",
    )
    parser.add_argument(
        "--optimization-level",
        type=int,
        default=1,
        choices=(0, 1, 2, 3),
        help="Preset transpiler optimization level.",
    )
    parser.add_argument(
        "--repetitions",
        type=int,
        default=1,
        help="Number of hardware runs to execute and aggregate (hardware mode only).",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Where to write the run summary JSON. Defaults depend on execution mode.",
    )
    parser.add_argument(
        "--save-circuit",
        default="assets/chsh_circuit.png",
        help="Where to save the logical CHSH circuit diagram.",
    )
    parser.add_argument(
        "--save-isa-circuit",
        default="assets/chsh_isa_circuit.png",
        help="Where to save the transpiled hardware-ready circuit diagram.",
    )
    return parser.parse_args()


def build_chsh_circuit(theta: float = THETA) -> QuantumCircuit:
    circuit = QuantumCircuit(2, name="chsh_witness")
    circuit.h(0)
    circuit.cx(0, 1)
    circuit.ry(theta, 0)
    return circuit


def to_float(value: Any) -> float:
    if hasattr(value, "item"):
        try:
            return float(value.item())
        except ValueError:
            pass
    return float(value)


def aggregate(values: list[float]) -> tuple[float, float, float]:
    if not values:
        return 0.0, 0.0, 0.0
    mean_value = mean(values)
    stdev_value = pstdev(values) if len(values) > 1 else 0.0
    ci95_value = 0.0 if len(values) <= 1 else 1.96 * (stdev_value / math.sqrt(len(values)))
    return mean_value, stdev_value, ci95_value


def count_two_qubit_gates(circuit: QuantumCircuit) -> int:
    return sum(1 for instruction in circuit.data if instruction.operation.num_qubits == 2)


def ideal_witness(circuit: QuantumCircuit) -> float:
    estimator = StatevectorEstimator()
    result = estimator.run([(circuit, WITNESS_OBSERVABLE)]).result()[0]
    return to_float(result.data.evs)


def save_circuit_figure(circuit: QuantumCircuit, output_path: str | None) -> None:
    if circuit is None or not output_path:
        return
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure = circuit.draw("mpl", idle_wires=False, style="iqp")
    figure.savefig(path, bbox_inches="tight")
    figure.clf()


def base_result(circuit: QuantumCircuit) -> dict[str, Any]:
    return {
        "experiment": "chsh_witness",
        "witness_label": WITNESS_LABEL,
        "theta_radians": THETA,
        "theta_degrees": math.degrees(THETA),
        "classical_bound": CLASSICAL_BOUND,
        "quantum_bound": QUANTUM_BOUND,
        "observable_terms": [
            {"pauli": label, "coefficient": coefficient}
            for label, coefficient in [
                ("ZZ", 1.0),
                ("ZX", 1.0),
                ("XZ", -1.0),
                ("XX", 1.0),
            ]
        ],
        "logical_depth": circuit.depth(),
        "logical_two_qubit_gate_count": count_two_qubit_gates(circuit),
        "logical_operation_counts": {
            name: int(count) for name, count in circuit.count_ops().items()
        },
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def summarize_run(witness: float, stddev: float, run_index: int) -> dict[str, Any]:
    abs_witness = abs(witness)
    return {
        "run_index": run_index,
        "witness": witness,
        "stddev": stddev,
        "abs_witness": abs_witness,
        "violates_classical_bound": abs_witness > CLASSICAL_BOUND,
    }


def run_local_experiment() -> dict[str, Any]:
    logical_circuit = build_chsh_circuit()
    witness = ideal_witness(logical_circuit)
    result = base_result(logical_circuit)
    run_summary = summarize_run(witness, 0.0, 1)

    result.update(
        {
            "mode": "local",
            "backend": "statevector_estimator",
            "instance": None,
            "job_id": None,
            "ideal_witness": witness,
            "run_count": 1,
            "witness": witness,
            "abs_witness": abs(witness),
            "stddev": 0.0,
            "mean_witness": witness,
            "witness_stddev_across_runs": 0.0,
            "witness_ci95": 0.0,
            "strict_success_rate": 1.0,
            "success_count": 1,
            "run_summaries": [run_summary],
            "violates_classical_bound": abs(witness) > CLASSICAL_BOUND,
            "transpiled_depth": None,
            "two_qubit_gate_count": None,
            "operation_counts": None,
            "run_summary": run_summary,
        }
    )
    return result


def run_hardware_experiment(
    instance: str,
    backend_name: str | None,
    optimization_level: int,
    repetitions: int,
) -> dict[str, Any]:
    logical_circuit = build_chsh_circuit()
    ideal_value = ideal_witness(logical_circuit)

    service = QiskitRuntimeService(instance=instance)
    backend = (
        service.backend(backend_name)
        if backend_name
        else service.least_busy(
            operational=True,
            simulator=False,
            min_num_qubits=2,
        )
    )

    pass_manager = generate_preset_pass_manager(
        backend=backend,
        optimization_level=optimization_level,
    )
    isa_circuit = pass_manager.run(logical_circuit)
    isa_observable = WITNESS_OBSERVABLE.apply_layout(isa_circuit.layout)

    estimator = Estimator(mode=backend)
    run_count = max(1, int(repetitions))
    run_summaries: list[dict[str, Any]] = []
    witness_values: list[float] = []
    estimator_stds: list[float] = []

    for run_index in range(1, run_count + 1):
        job = estimator.run([(isa_circuit, isa_observable)])
        pub_result = job.result()[0]
        witness = to_float(pub_result.data.evs)
        std = to_float(pub_result.data.stds)
        run_summaries.append({"job_id": job.job_id(), **summarize_run(witness, std, run_index)})
        witness_values.append(witness)
        estimator_stds.append(std)

    mean_witness, witness_stdev, witness_ci95 = aggregate(witness_values)
    mean_estimator_stddev = mean(estimator_stds)
    abs_witness_values = [abs(witness) for witness in witness_values]
    violations = [value > CLASSICAL_BOUND for value in abs_witness_values]
    success_count = sum(1 for success in violations if success)
    strict_success_rate = success_count / run_count

    result = base_result(logical_circuit)
    result.update(
        {
            "mode": "hardware",
            "ideal_witness": ideal_value,
            "run_count": run_count,
            "backend": backend.name,
            "instance": instance,
            "job_id": run_summaries[0]["job_id"],
            "witness": mean_witness,
            "abs_witness": mean(abs_witness_values),
            "stddev": mean_estimator_stddev,
            "witness_stddev_across_runs": witness_stdev,
            "witness_ci95": witness_ci95,
            "strict_success_rate": strict_success_rate,
            "success_count": success_count,
            "run_summaries": run_summaries,
            "violates_classical_bound": mean(abs_witness_values) > CLASSICAL_BOUND,
            "transpiled_depth": isa_circuit.depth(),
            "two_qubit_gate_count": count_two_qubit_gates(isa_circuit),
            "operation_counts": {
                name: int(count) for name, count in isa_circuit.count_ops().items()
            },
            "run_summary": {
                "first_run_job_id": run_summaries[0]["job_id"],
                "first_run_witness": run_summaries[0]["witness"],
                "first_run_stddev": run_summaries[0]["stddev"],
            },
            "all_abs_witness_values": abs_witness_values,
        }
    )
    return result


def main() -> None:
    args = parse_args()

    if args.mode == "hardware" and args.repetitions < 1:
        raise ValueError("--repetitions must be >= 1")

    result = (
        run_local_experiment()
        if args.mode == "local"
        else run_hardware_experiment(
            instance=args.instance,
            backend_name=args.backend,
            optimization_level=args.optimization_level,
            repetitions=args.repetitions,
        )
    )

    logical_circuit = build_chsh_circuit()
    save_circuit_figure(logical_circuit, args.save_circuit)

    output_path = Path(
        args.output
        or (
            "results/chsh_witness_local.json" if args.mode == "local" else "results/chsh_witness_result.json"
        )
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"Backend: {result['backend']}")
    print(f"Job ID: {result['job_id']}")
    print(f"Ideal {WITNESS_LABEL}: {result['ideal_witness']:.6f}")
    print(f"Measured {WITNESS_LABEL}: {result['witness']:.6f} +/- {result['stddev']:.6f}")
    if args.mode == "hardware" and args.repetitions > 1:
        print(
            f"Runs: {args.repetitions} | Strict metric success: {result['success_count']}/{args.repetitions} "
            f"({result['strict_success_rate']:.2%})"
        )
        print(f"Aggregate CI95 on mean S2: +/- {result['witness_ci95']:.6f}")
    print(f"Classical bound: {CLASSICAL_BOUND:.6f}")
    print(f"Quantum bound: {QUANTUM_BOUND:.6f}")
    print(f"Violation (mean abs witness > bound): {result['violates_classical_bound']}")
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
