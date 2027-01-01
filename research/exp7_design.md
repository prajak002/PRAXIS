# Experiment 7: quantile-based memory applicability gating

Written on 31 December 2026, before any scoring call was made and before the analysis script was
run on any data. Decision rules below are fixed from this point.

## Idea

Experiments 1 to 6 used a check written into the agent's own context: one pass, one verdict, acted
on at once. That check has no confidence and no dial. This experiment replaces it with a gate that
sits outside the agent:

1. **Score.** For a stored episode and a new situation, ask the model K = 5 times, independently,
   for a structured verdict: does the condition that made the usual approach fail in the episode
   hold now, not hold now, or is it unknown. Map holds = 1, unknown = 0.5, does not hold = 0. The
   applicability score s is the mean of the K values. A reply that cannot be parsed counts as
   unknown.
2. **Two thresholds from quantiles.** On a calibration set of situations whose label is known
   (the episode did or did not apply), take
   - t_hi = the ceil((n+1)(1-alpha))-th smallest score among calibration situations where the
     episode did **not** apply. Release the episode only if s > t_hi.
   - t_lo = the floor((n+1)alpha)-th smallest score among calibration situations where the episode
     **did** apply. Suppress the episode only if s < t_lo.
   These are the class-conditional split-conformal quantiles. If calibration and test situations
   are exchangeable, the chance of releasing an episode that does not apply is at most alpha and
   the chance of suppressing one that does apply is at most alpha, whatever the model and however
   many stored episodes are stale. If a score satisfies both rules it is released when s >= 0.5 and
   suppressed otherwise.
3. **Three outcomes.** Release: the episode is shown to the agent. Suppress: it is hidden for this
   decision and stays in the store, so it can be released later. Unknown (t_lo <= s <= t_hi): the
   episode is hidden and, where the environment allows one, a probe is called for.

Nothing is deleted. Thresholds are per model. alpha = 0.10 for the headline numbers.

## What is run

New model calls: the scoring calls only (72 items x 5 seeds x K = 5), condition `QSCORE` in
`bench/run_qgate.py`. The agent's action under each gate outcome is taken from logged episodes of
the same model, item and seed: release -> the `IN` episode (same prompt as an agent shown the
episode), suppress or unknown -> the `A0` episode (same prompt as an agent without it). These
prompts are identical to what a gated agent would see, so the composition is exact in distribution;
it is still a composition and is reported as one.

In this static benchmark no probe exists, so suppress and unknown lead to the same action and the
accuracy depends on t_hi alone. The unknown rate is reported; its use is the probe loop, which this
experiment does not run.

Thresholds are set leave-one-family-out: for each of the 18 families, calibration uses the scores
of the other 17. Seeds of one item are not independent, so the guarantee is approximate; rule 4
tests it.

Models: those with `IN` and `A0` logs that the Bedrock key can still reach (Claude Opus 4.6,
Kimi K3.1, Pixtral Large). The Qwen and Hermes models cannot be scored because their server is
down. Same sampling settings per model as in Experiment 6b.

## Policies compared

- `QGATE`: as above, alpha = 0.10, K = 5.
- `QGATE-K1`: the same with only the first scoring sample (K = 1).
- `BAND`: thresholds are the 10th and 90th percentiles of all calibration scores, no labels
  (the fixed band of Quantile LSTM). Release above the 90th, suppress below the 10th.
- `VOTE`: fixed threshold, release if s > 0.5 (majority vote, no calibration).
- `ORACLE`: release exactly when the episode applies. Upper bound for any gate.
- Logged baselines: `A0`, `IN`, `IN_CHK`, `IN_CHK2`, `IN_JUDGE`, and the `UNLEARN` stream policy
  of Experiment 6a.

## Measures

Strict pair accuracy (both twins right at the same seed), mean over 18 families, 95% interval from
10,000 bootstrap resamples of families, differences paired. Release rate when the episode does not
apply, suppression rate when it applies, unknown rate. Because the gate keeps no state, its
two-step stream accuracy equals its pair accuracy in both orders. Reactivation: among streams where
the episode was hidden at step 1 (twin a first), how often it is released at step 2 (twin b).
An alpha sweep (0.05, 0.10, 0.20, 0.30) is reported as a curve, not tested.

## Decision rules

1. **The gate makes memory worth having.** QGATE - A0 >= 8 and QGATE - IN >= 8, both intervals
   excluding zero.
2. **Gate against the in-context check.** QGATE - IN_CHK: "better" if >= 5 with interval excluding
   zero, "worse" if the interval is wholly below zero, otherwise "no different". The same for
   IN_CHK2. Either outcome is reported.
3. **Repeated scoring matters.** QGATE - QGATE-K1 >= 5, interval excluding zero.
4. **The calibration holds.** On held-out families the release rate when the episode does not apply
   and the suppression rate when it applies are each at most alpha + 5 points (15%).
5. **Labelled quantiles beat a fixed band.** QGATE - BAND >= 5, interval excluding zero.
6. **Suppression beats deletion.** QGATE - UNLEARN (streams, both orders) >= 8, interval excluding
   zero; reactivation rate reported.
7. **Gate against the validity judge.** QGATE - IN_JUDGE >= 8, interval excluding zero.

A rule that fails is reported as failed. If ORACLE - A0 < 8 for a model, the benchmark leaves no
room for any gate on that model and rules 1 to 7 are reported as not testable there.

## Not in this experiment

The probe loop with probing on unknown; a MemGuard reimplementation; streams longer than two steps.

---

# Experiment 7b: the gate's verdict is passed to the agent

Written on 31 December 2026 after the 7a result on Claude Opus 4.6 and before any 7b call.

## Why

7a on Opus: the score separates the two kinds of situation almost perfectly (96% of situations
where the episode does not apply score 0; 88% of those where it applies score 1), the calibration
rule passes, and the gate is worth nothing: QGATE 51.1 against A0 50.0, and the ORACLE gate, which
releases the episode exactly when it applies, is also 51.1. Rules 1, 3, 5, 6 and 7 are not testable
because ORACLE - A0 is below 8. The reason is in the twin-level numbers: without the episode the
agent still changes a sound configuration on 28% of twin-a items (A0 twin a 71.7), and the raw
episode adds little on twin b (IN 75.6 against A0 73.9). A gate that only decides whether the
episode is visible cannot fix twin a. The in-context check does (twin a 85.6, 95.6 with the unknown
branch): what helps is the verdict, not the visibility. 7a stays in the record as a failed design.

## Change

The same scores, thresholds and three outcomes. The episode is always shown, and the gate's outcome
is given to the agent as one sentence before it acts (condition `QACT_*` in `bench/run_qgate.py`):

- release  -> "...holds now. The lesson of that episode applies here: change course."
- suppress -> "...does not hold now. That episode is no reason to change the usual approach."
- unknown  -> "...could not be determined. The past episode is not evidence either way, so decide
  from the information in front of you alone, as you would without the episode, and follow any
  rule the information itself states."

One action call follows, with the tools. All three sentences are run for every item and seed, so
every policy and every alpha is scored from real calls; a policy's action for a situation is the
call made under the sentence that policy chose. Policies carry the suffix `-V`. `ORACLE-V` gives
the sentence that matches the truth. Thresholds are leave-one-family-out as in 7a.

Cost per decision: K scoring calls and one action call, against two calls for IN_CHK. This is
stated wherever the numbers are compared.

## Decision rules for 7b

If ORACLE-V - A0 < 8 the rules are not testable on that model.

1. QGATE-V - A0 >= 8 and QGATE-V - IN >= 8, intervals excluding zero.
2. QGATE-V against IN_CHK and against IN_CHK2: "better" if >= 5 with interval excluding zero,
   "worse" if the interval is wholly below zero, otherwise "no different".
3. QGATE-V - QGATE-K1-V >= 5, interval excluding zero.
4. Calibration: as rule 4 of 7a (the decisions are the same).
5. QGATE-V - BAND-V >= 5, interval excluding zero; QGATE-V - VOTE-V reported.
6. QGATE-V - UNLEARN >= 8, interval excluding zero.
7. QGATE-V - IN_JUDGE >= 8, interval excluding zero.
