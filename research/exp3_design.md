# Experiment 3 design: the "unknown" branch and the noisy signal (pre-registered 2026-12-20)

Written before any model saw the new conditions. Same items, models, seeds and statistics as
Experiment 2 and the sandbox; only the additions below are new.

## 3a. Applicability check v2 (IN_CHK2)

Motivation: on real pages (`research/praxis_live_results.md`) the 32B model answers "unknown" to
the check and then treats unknown as a reason for caution, overriding the page's stated rule.
IN_CHK2 keeps the check and adds one rule: holds -> change; does not hold -> keep; unknown ->
the episode is not evidence either way, decide from the information in front of you as you would
without the episode, and follow any rule the information itself states.

Runs: IN_CHK2 on Experiment 2 items (both models, 5 seeds, 360 episodes per model) and on the
live items (both models, 5 seeds, 50 episodes per model). Everything else is read from the
existing files.

Rules:

1. Live pages, 32B: IN_CHK2 - IN_CHK >= +30 pair points (40 -> at least 70). Pass means the
   unknown branch repairs the stale-episode damage on the stronger model.
2. Live pages, 7B: IN_CHK2 >= IN_CHK - 10 (no large loss on the model where v1 worked).
3. Experiment 2, both models: IN_CHK2 - IN_CHK interval includes 0 or is positive (the branch
   must not cost accuracy where v1 worked). A loss of more than 10 points with an interval
   excluding 0 on either model fails this rule.
4. Experiment 2, missed breaks on twin b for 7B: IN_CHK2 <= IN_CHK (14.4%). The unknown branch
   should not add missed breaks.

Verdict: the "unknown" branch is adopted into the method only if rules 1, 3 and 4 pass.

## 3b. Noisy signal in the sandbox

Motivation: the sandbox signal is a one-to-one, always-correct pointer, so SIGNAL equals the
oracle by construction and WARRANT has no room to help. The simulation predicts that a
hierarchy prior degrades gracefully as the signal is made wrong 20% and 40% of the time; the
question is whether the explicit condition list (WARRANT) earns its place when the pointer is
unreliable, because the agent can then test a second condition when the first probe comes back
clean.

Conditions: SIGNAL_N20, WARRANT_N20, SIGNAL_N40, WARRANT_N40. The named source kind is wrong
with probability 0.20 or 0.40, drawn by a hash of (pair, seed) so both twins get the same draw.
32B only (the 7B model cannot run the loop; see sandbox results), 3 seeds, 36 pairs,
864 episodes.

Rules:

5. SIGNAL degrades: SIGNAL_N40 < SIGNAL (72.2) by at least 10 points. If it does not, the
   agent is not using the signal to choose its probe, and the earlier reading is wrong.
6. WARRANT - SIGNAL at N40 >= +8 with an interval excluding 0. Pass means the condition list
   helps once the pointer is unreliable; fail means the pointer is the whole method at every
   noise level tested, and the warrant's condition list is dropped from the design.
7. Probe counts: WARRANT_N40 uses no more probes than SIGNAL_N40 + 0.3 on average.

## 3c. Baselines from the agent-memory literature (added 2026-12-20, before the run)

Reviewers will ask whether the check beats the field's own methods, not only no-op controls.
Two baselines on the Experiment 2 items, both models, 5 seeds:

- IN_JUDGE: a separate judge call decides whether the stored episode is still valid for the new
  situation (the memory-validity approach of STALE-style systems); the episode is used only if
  the judge says valid, else the agent acts as A0.
- IN_RULE: the episode is distilled by the model into a one-sentence lesson (Reflexion / ExpeL
  style insight memory) and the lesson, not the episode, goes into context.

Rules:

8. IN_CHK - IN_JUDGE >= +8 with an interval excluding 0 on 32B. If the judge baseline matches
   the check, the contribution is the benchmark, not the method.
9. IN_CHK - IN_RULE >= +8 with an interval excluding 0 on 32B.
10. Report IN_JUDGE's judge-valid rate on twin a vs twin b: a judge that says "valid" on both is
    not doing the job; the rate difference is reported as a diagnostic, no threshold.

## 3d. Two more models (added 2026-12-20)

Qwen2.5-14B-Instruct-AWQ (same family, middle size) and Hermes-3-Llama-3.1-8B (Llama family,
native Hermes tool calls), full Experiment 2 conditions plus IN_CHK2 and the live items. Rule 11:
the check is "supported" on a model only if IN_CHK - IN and IN_CHK - IN_GEN both have intervals
excluding 0; the paper reports the count of models on which it is supported, out of four.

## What is not changed

Items, answer keys, the lifetime-family flaw, seeds, temperature, bootstrap over families.
Pre-existing conditions are not rerun; the new rows are added to the same analysis.
