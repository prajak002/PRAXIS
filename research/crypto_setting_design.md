# Setting D: cryptographic deployments (design, 2026-12-20)

Status: design and benchmark drafted; nothing has been run on a model. Companion files:
`exp2_crypto_design.md` (pre-registration), `crypto_literature.md`, `bench/crypto_world.py`,
`bench/items_crypto.py`, `bench/run_crypto.py`.

## Why this setting

MLSR v3 lists three settings and cuts tool-use workflows first. Cryptographic deployments replace
it. They fit the PRAXIS audit rules better than any existing setting:

- Written ground truth: deprecation dates, version ranges, codepoints, release notes, CA ballots
  (`crypto_literature.md`). Twin-a items are facts; twin-b items are the same surface with one
  mechanism broken.
- Outcome-only feedback is the real condition, not a simulation choice: a handshake or interop
  test passes or fails and says nothing about which of several negotiated parameters broke.
- Shifts are sparse: a notice breaks one assumption; the rest of a working configuration stands.
- The common-sense step is sharp and testable: read the direction (hardness result vs speedup),
  the scope (which parameter set, version, date), the peer, the lifetime and the verifier.

Two corrections that motivated the setting. The CVP item in the OpenAI release is a hardness-of-
approximation result (n^(1/400)); it supports lattice assumptions and is far from any factor a
scheme relies on. The 5 Dec 2026 statement changes the clock (H1 2027), not the algorithm choice,
and explicitly leaves the NIST PQC standards unaffected. An agent that treats either as a reason
to change a lattice-based configuration fails the Warrant trap: same surface, different mechanism.

Boundary: defensive only. No agent searches for or exploits a weakness. Shifts are injected as
published-style notices; hidden state stays behind the MCP exclusion boundary.

## Mapping onto PRAXIS, Warrant and MLSR

| PRAXIS / Warrant / MLSR | Crypto |
|---|---|
| Institution acted on from outside | The deployment's stack plus the bodies around it: standards body, regulator, CA, library vendor, the peer |
| Skill as causal graph | Choose algorithm and parameters; negotiate with the peer; build and pin the implementation; protect stored data; verify identities |
| Mechanism types | `assumption`, `policy`, `peer`, `impl`, `lifetime`, `trust` |
| Warrant conditions with probes | "assumption holds at this set" (advisory detail); "set allowed by binding policy" (policy status); "peer offers a common group" (capability scan); "pinned version outside affected range" (changelog); "X + Y < Z" (data register); "verifier accepts the type issued" (CA bulletin + test verification) |
| Defeaters | Reproduced speedup at this set; disallow date inside migration time; peer downgrade; version in range; retention longer than Z - Y; CA switches issuance type |
| Blinded judge | Sees the condition and evidence table ("hardness result, factor n^(1/400), attack cost unchanged"), never the headline |
| Outcome-only diagnosis | Group interventions: swap groups of components for known-good stand-ins in a sandbox, re-run the interop test. k log(n/k) bound unchanged |
| Beliefs shared by mechanism type | `policy` here behaves like `timing` in the institution world: a dated policy fact. The transfer test is H3 |

## "Hyperbolic time-space", made concrete

Interpretation (mine, to be confirmed):

1. Hierarchy. The dependency structure is a tree: math -> algorithm -> parameter set ->
   {policy, implementation} -> {peer stack, deployment} -> {trust store, data}. Trees embed with
   low distortion in hyperbolic space and poorly in flat space. The belief model uses tree
   distance from the shifted node (`crypto_world.hierarchy_prior`): a shift at `math` puts 0.88
   of the prior on `assumption`, 0.04 on `policy`, 0.006 on `lifetime`. This replaces the
   text-similarity prior and is testable as H4 (fewer interventions to localise).
2. Multi-scale time. Each item carries a Mosca triple (X data lifetime, Y migration time, Z threat
   arrival). The judge's reuse rule gets a time term: reuse is allowed only while X + Y < Z;
   otherwise adapt now even if every other condition holds. This is the `lifetime` mechanism.
   Accelerated simulated time (playing forward years of synthetic notices in the sandbox to find
   fragile conditions) is a later tool, not part of Experiment 2.

## Hypotheses (kill criteria in `exp2_crypto_design.md` for H1, H2; the rest need the probe loop)

| # | Hypothesis | Kill |
|---|---|---|
| H1 | Plain agents misread direction and scope: A0 pair accuracy well under 85%, with false alarms on twin a | A0 >= 85% or both error rates under 10% |
| H2 | The applicability check (IN_CHK) beats episode-only and generic-reflection by >= 8 points | Gain under 8 or interval includes 0 |
| H3 | Mechanism-type beliefs learned in the institution world cut interventions in the crypto world on first exposure | No reduction vs uniform prior |
| H4 | Tree-distance prior localises the broken component in fewer interventions than text similarity | No saving |
| H5 | A time-aware judge lowers both over-migration cost and under-migration exposure | Improves one only at the other's expense |
| H6 | With outcome-only feedback the method beats step-verifier repair; within a small margin when full checks exist | Wins only with checks present |

Main risk: the direction failure may vanish on frontier models. Then the finding is "small open
models misread notices", and the contribution is the benchmark plus outcome-only localisation
(H4, H6), which do not depend on H1.

## Common-sense principle list (PR6 condition)

Direction; scope; peer; implementation; lifetime; trust. Text in `items_crypto.PRINCIPLES`.
Experiment 1 found the principle gain survives removing the matching principle, so PRX
(unrelated) and PR5 (matching removed) controls are kept.

## What exists and what is needed

Built today: simulator with self-test, 36 pairs with sources, runner with mock pipeline check,
analysis, GPU script, pre-registration. Needed: a GPU box (the previous vast.ai instance is gone),
`pip install openai` locally if the runner is driven from here, and three to five people with
TLS/PKI or PQC migration experience for two hours each to check the items.
