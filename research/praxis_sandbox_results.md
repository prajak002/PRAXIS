# Sandbox results: the agent inside the probe loop, outcome-only (2026-12-20)

Simulator: `bench/crypto_world.py` (hidden conditions, read-only probes, computed key).
Runner: `bench/run_sandbox.py`; script `bench/run_sandbox_clean.sh`. Qwen2.5-32B-AWQ and 7B, vLLM,
temperature 0.7, 3 seeds, 36 pairs (72 items, cue hidden), budget 3 probes, 4 agents.
864 multi-turn episodes per model, 0 errors, every episode ended in an action.
Raw: `outputs/sandbox_qwen2.5-*.jsonl`. Tables: `outputs/sandbox_summary.txt`.
(An earlier 32B run lost its server mid-way: 530 of 864 episodes errored; kept as
`outputs/sandbox_qwen2.5-32b-awq.cut.jsonl`, not used.)

Agents: NOPROBE (budget 0), PLAIN (probe tools, no guidance), SIGNAL (the event line names its
source kind: preprint, policy notice, scan, changelog, data register, CA bulletin), WARRANT (the
six conditions the configuration rests on, each tied to its probe, with the rule "test the
condition the event most plausibly touches; keep only if every checked condition holds").

## Pair accuracy, % (strict), 95% intervals over 18 families

| Agent | 32B | probes | right probe | false alarm a | kept on b | 7B | probes | right probe |
|---|---|---|---|---|---|---|---|---|
| NOPROBE | 0.0 | 0 | 0 | 33.3 | 66.7 | 0.9 | 0 | 0 |
| PLAIN | 24.1 [10.2, 40.7] | 2.93 | 44.9 | 25.0 | 47.2 | 1.9 [0.0, 4.6] | 2.15 | 36.1 |
| SIGNAL | **72.2 [54.6, 88.0]** | 2.53 | 84.3 | 0.9 | 25.9 | 21.3 [8.3, 37.0] | 1.84 | 73.1 |
| WARRANT | 66.7 [48.1, 83.3] | 2.28 | 83.3 | 3.7 | 25.0 | 15.7 [3.7, 30.6] | 2.20 | 76.9 |

Contrasts (32B): SIGNAL - PLAIN = +48.1 [30.6, 65.7]; WARRANT - PLAIN = +42.6 [23.1, 63.0];
WARRANT - SIGNAL = -5.6 [-13.9, 0.9]. 7B: SIGNAL - PLAIN = +19.4 [6.5, 35.2];
WARRANT - SIGNAL = -5.6 [-13.0, 0.9].

## Findings

1. Without probes nothing works (0%): the twins are identical without evidence, as designed.
   With probes but no guidance the 32B agent finds the right source less than half the time and
   lands at 24%.
2. **Knowing where to look is the whole effect.** Naming the event's source kind takes the 32B
   agent from 24 to 72 and the right-probe rate from 45 to 84%; false alarms on twin a vanish
   (0.9%). This is the hierarchy-prior result (`sim_hierarchy.py`) reproduced with a language
   model in the loop: the agent needs the shift signal, not more budget.
3. **The warrant adds nothing over the signal** (-5.6, interval includes 0). It uses slightly
   fewer probes (2.28 vs 2.53). The explicit condition list is not what helps; the pointer to the
   right source is. For H3 of the Warrant design (roles and condition lists beat a single
   agent at equal compute) this is a first negative data point.
4. The 7B model cannot run the loop: 2% plain, 21% with the signal; it probes the right source
   (73%) and then still acts wrongly, with 47 to 66% false alarms. Multi-turn tool use is the
   bottleneck, not reading.
5. Lifetime (Mosca) pairs: 0% in every agent on both models. The agent reads X, Y, Z and does
   not do the sum, or does it and picks `enable_hybrid_key_exchange`, which the key does not
   accept (the same key flaw as in Experiment 2). Both are open.
6. Remaining 32B misses with the signal are on twin b (kept a broken configuration 26% of the
   time), concentrated in peer (72) and assumption (78): the agent sees "17,900 handshakes
   failed, no shared group" and still keeps the configuration about a quarter of the time.

## Against the pre-set rule

"WARRANT - PLAIN >= 8 with interval excluding 0, and fewer probes": met on 32B (+42.6; 2.28 vs
2.93 probes) and on 7B (+13.9 [1.9, 29.6]; 2.20 vs 2.15, not fewer). But the SIGNAL control,
added to separate the pointer from the condition list, takes the whole gain. Verdict: the
rule is met and the claim is not, because the control explains it.

## Limits

- 3 seeds, 18 families: wide intervals. One simulator by one author; the event-to-source map
  is one-to-one, which makes the signal unusually clean. A noisy-signal run (as in the
  simulation, 20-40% wrong) is the next test and was not run.
- No probe costs beyond the budget; no partial-validity or validity-flip streams were run with
  a model, only in the simulator self-test.
