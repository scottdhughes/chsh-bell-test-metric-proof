# CHSH Theory Notes

## The Setup

The CHSH inequality is a Bell inequality for two distant parties, each of whom chooses between two binary observables. The classical statement is simple:

`|S| <= 2`

for any model based on local hidden variables.

In this repository, we use the witness

`S2 = <ZZ> + <ZX> - <XZ> + <XX>`

where each expectation value is evaluated on a 2-qubit state.

## The Quantum State

The circuit first prepares the Bell state

`|Phi+> = (|00> + |11>) / sqrt(2)`

using:

1. `H` on qubit 0
2. `CX` from qubit 0 to qubit 1

That state is maximally entangled, which is exactly why it can violate a Bell inequality.

## Why The `RY(pi/4)` Rotation Matters

The Bell state alone is not enough. To reach the strongest CHSH witness, the measurement settings must be chosen carefully. In this repo, the single-qubit rotation

`RY(pi/4)`

on qubit 0 changes the effective measurement basis so that the `S2` combination reaches the Tsirelson bound in the ideal case:

`|S2| = 2 * sqrt(2)`

That value is the maximum allowed by quantum mechanics.

## Why We Use `EstimatorV2`

This experiment is naturally stated in terms of expectation values, not shot-count histograms. `EstimatorV2` is the right primitive because it directly evaluates Pauli observables on a circuit.

That lets the code stay close to the actual physics:

- prepare the state
- define the observable
- estimate `<observable>`

instead of manually changing measurement bases and reconstructing the correlators from counts.

## Why This Is A Strong Demo

A CHSH witness is a compact but meaningful result:

- It is only a 2-qubit circuit, so it is realistic on real hardware.
- It uses entanglement in a way that produces a testable non-classical claim.
- It is easy to explain in a README, an interview, or a code review.

The point is not raw scale. The point is that the measured quantity has a direct interpretation in quantum foundations.
