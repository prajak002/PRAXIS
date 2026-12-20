# ICML 2027 plan (written 2026-12-20)

Deadlines (official): abstract 14 Jan 2027, paper 22 Jan 2027, both AoE. 8 pages main text.
Working title: "Does the experience still apply? Testing event-driven invalidation of agent
memory under outcome-only feedback".

## What an ICML reviewer will ask, and the state of each answer

| Reviewer question | State on 2026-12-20 | What closes it | Owner / when |
| --- | --- | --- | --- |
| Is the problem new? | Audit of 181 items; memory-transfer line (STALE, MemTrapBench, DejaVuBench) is adjacent | Related-work section that positions against those three with a table of what each measures; cite AgentAbstain and the PQC agent benchmarks | draft by 28 Dec |
| Is the benchmark sound? | 72 + 72 + 10 items, one author, two known key flaws | Fix lifetime key or drop those families; second annotator on all crypto pairs (agreement reported); release `data/praxis_bench_v0` with scorer | annotator needed; by 5 Jan |
| Is the effect real? | IN_CHK supported in two settings, pre-registered in one; wide intervals (18 families) | Exp 3 (running): IN_CHK2 both models, both settings. Add 2 more models (Llama-3.3-70B-AWQ or Qwen3; one API frontier model if a key is available) | GPU runs 21-30 Dec; API key from the user |
| Is it just prompting? | IN_GEN control of equal form exists; PR6/PRX controls exist | Add a retrieval baseline (memory retrieved by similarity, no check) and a "verify by LLM judge" baseline (STALE-style) so the check is compared with the field's methods, not only with no-op controls | 26-31 Dec |
| Does it hold with the agent in the loop? | Sandbox: signal explains the gain; warrant adds nothing | Exp 3b (running): noisy signal; report whether the condition list earns its place at 20/40% noise | result by 21 Dec |
| Does it hold outside the benchmark? | Live pages: 32B check fails on "unknown"; 7B fine | Exp 3a (running) tests the unknown branch; extend live set to 20 pairs across GitHub, docs sites, YouTube About panels | 2-8 Jan |
| Statistics | Bootstrap over families, 5 seeds | Keep; add per-model paired bootstrap for contrasts (already), report n and seeds in every table; add a power note on 18 families | with the draft |
| Reproducibility | Code + raw episodes on GitHub, page on HF | Add `requirements.txt`, pinned vLLM version, one script per table; data card done | 29 Dec |
| Ethics / safety | Defensive crypto only, read-only live pages | One paragraph in the paper; no attack content; the live set uses public pages and no accounts | with the draft |

## Experiments still to run, in priority order

1. Exp 3a and 3b (running now): the "unknown" branch; noisy-signal sandbox. Rules in `research/exp3_design.md`.
2. Third and fourth open model on Exp 2 and live (Qwen3-32B or Llama-3.3-70B-AWQ fit the 32 GB card with AWQ). Same seeds.
3. Baselines from the literature on Exp 2: similarity retrieval without check; LLM-judge verification of the memory.
4. One frontier model on Exp 2 + live (needs an API key from the user; roughly 4,000 calls per model).
5. Lifetime families: rewrite the key (accept hybrid key exchange as a second correct action, or make the cue unambiguous) and rerun those 6 families only.
6. Live set to 20 pairs; matched episodes that do apply (so the live test has both error directions).

## Paper outline (8 pages)

1. Introduction: the invalidation problem; the two failure directions; the check; contributions (benchmark, method, two negative results that bound the method).
2. Related work: memory transfer and staleness; abstention; theory-of-mind-to-action; PQC agent benchmarks.
3. PRAXIS Bench: minimal pairs; two settings; ground truth; conditions; pre-registration.
4. Method: the applicability check, v1 and v2 (unknown branch); the warrant and the probe loop.
5. Results: Exp 1 and 2 across models; Exp 3; sandbox with noise; live pages.
6. Analysis: knowing-doing gap in both directions; where the pointer is the whole effect; cost of the check (missed breaks).
7. Limitations and ethics.
Appendix: all prompts, all items, item flaws, per-principle tables, simulation.

## Timeline

- 21 Dec: Exp 3 results into the results notes and the page.
- 22-26 Dec: models 3 and 4; baselines; requirements and scripts.
- 27-31 Dec: full draft v1 in the ICML template; figures from `praxis_results.html` data.
- 1-8 Jan: second annotator pass; live set extension; frontier model if a key arrives.
- 9-13 Jan: draft v2; internal review; abstract on 14 Jan.
- 15-21 Jan: final numbers, polish, submit by 22 Jan AoE.
