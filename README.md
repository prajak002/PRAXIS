# PRAXIS

Research notes for one question: can an agent acting on an institution from outside judge
whether an available action is practically sensible, by modelling the recipient as a process?

Status: Experiments 0 and 1 run (institution setting); Experiment 2 (cryptographic setting), the
probe-loop sandbox and a read-only live-page pilot run on 2026-12-20.

Report: `REPORT.md` (problem, what we did, existing work, results, next work, glossary).
Interactive results page with charts: https://huggingface.co/spaces/Pras13/praxis-results
(source: `research/praxis_results.html`).

Read in this order:

1. `research/praxis_novelty_audit.md` - what is already done and the one gap that survives
2. `research/praxis_first_deliverable.md` - definition, three approaches, falsification test, low-data protocol
3. `research/praxis_exp0_results.md`, `research/exp1_design.md`, `research/praxis_exp1_results.md` - what was run and found
4. `research/warrant_system_design.html`, `Warrant_v2_system_design.docx`, `MLSR_v3_system_design.docx` - the designs that followed
5. `research/crypto_setting_design.md`, `research/exp2_crypto_design.md`, `research/crypto_literature.md` - Setting D (crypto)
6. `research/praxis_exp2_results.md`, `research/praxis_sandbox_results.md`, `research/praxis_live_results.md` - what Setting D found
7. `research/praxis_literature.md` and `research/praxis_related_work.csv` - 181 items, with reading depth per item
8. `research/raw/` - the five raw audit files

Code: `bench/items*.py` (items), `bench/run_exp*.py` and `bench/run_crypto.py` (runners), `bench/world.py` and
`bench/crypto_world.py` (simulators with hidden conditions; `python bench/crypto_world.py selftest`).
