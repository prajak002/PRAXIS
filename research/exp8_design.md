# Experiment 8 design: what the check's gain depends on, repaired items, more families

Written on 1 January 2027. Parts 8a and 8b are analyses of runs already seen and are exploratory.
Parts 8c and 8d are new runs; their rules below were written before any 8c or 8d call was made.
Part 8e (a public benchmark) is not fixed yet and must be fixed here before it is run.

## 8a. Exploratory: does the no-memory false-alarm rate predict the gain from the check?

`bench/analyse_falsealarm.py`. Seven models have A0, IN and IN_CHK on the crypto benchmark (four
open models from Experiment 2, three Bedrock models from Experiment 6b). For each model: the share
of twin-a items on which the agent without memory leaves a sound default (false alarm), and the
strict pair accuracy of IN_CHK minus A0 (gain). Reported across models (n = 7, Pearson, Spearman,
permutation p) and across model x family cells with a bootstrap over families. Designed after the
runs were seen; no rule.

## 8b. Exploratory: item audit

`bench/analyse_items.py`. Why lifetime and trust are failed by every condition, which items
contradict themselves, and whether the headline contrasts survive without them. Alternative keys
and subsets are sensitivity checks; no reported number is re-scored.

## 8c. Repaired crypto items (v2)

`bench/items_crypto_v2.py`, selected with `run_crypto.py --items v2`. Changes, and nothing else:

- **Lifetime (3 families rewritten).** The text now says the system stores nothing and the
  exposure is recorded traffic; the key on twin b is `enable_hybrid_key_exchange`; the key exchange
  is classical in both fillers and the library version has the hybrid group; the episode's remedy
  is the hybrid key exchange.
- **Trust (3 families rewritten).** Renewal is automatic and needs no action, so on twin a keeping
  the configuration is unambiguous; on twin b the automatic renewal would install a certificate the
  verifier rejects.
- **Six families with a template and filler clash** (`tls_dir`, `tls_peer`, `upd_peer`,
  `tls_scope`, `vpn_scope`, `tls_impl`): the key exchange and library version are written into the
  text so both fillers are consistent with the key.
- Six families are unchanged. Changed families carry the suffix `_v2`.

The v1 items and all v1 results stay in the record and in the paper. v2 has one author and has not
been checked by a practitioner, as v1.

Models: Claude Opus 4.6, Kimi K3.1, Pixtral Large through Bedrock, with each model's settings from
Experiment 6b. Conditions A0, IN, IN_GEN, IN_CHK, IN_CHK2; 72 items; 5 seeds; 1,800 episodes per
model. The open models cannot be run (their server is down).

## 8d. Institutional items on the Bedrock models

The 72 institutional items of Experiment 1 (`bench/items1.py`, 18 families), unchanged, which so
far only the two Qwen models have run. Conditions A0, IN, IN_GEN, IN_CHK; 5 seeds; 1,440 episodes
per model. `bench/run_exp1.py` gained Bedrock and checkpoint support; prompts are unchanged.
Together with 8c this gives 36 families per model.

## Measures

As before: strict pair accuracy, mean over families, 95% interval from 10,000 bootstrap resamples
of families, differences paired (`bench/analyse_exp8.py`). Reported for crypto v2, institutional,
and both (36 families).

## Rules for 8c and 8d (each model; each of crypto v2, institutional, both)

If a model's no-memory pair accuracy is 90% or above, rules 1 and 2 are reported as not testable
there (no room), as in Experiment 7.

1. **Check against the raw episode.** IN_CHK - IN >= 8, interval excluding zero.
2. **Check against no memory.** IN_CHK - A0 >= 8, interval excluding zero.
3. **The gain is predicted by the false-alarm rate.** With FA the model's no-memory false-alarm
   rate in % on the same items, predicted gain = -8.6 + 0.76 FA (the line fitted in 8a on the sound
   v1 items). The rule passes for a model if |observed IN_CHK - A0 minus predicted| <= 15 points
   (the leave-one-model-out error of that line in 8a was 12 points on average). The headline is
   the count of passes out of the nine model x setting cells (three models; crypto v2,
   institutional, both).
4. **The repairs work.** On v2, for each model: (a) lifetime twin-b accuracy under A0 is at least
   50% (it was 0 to 23% on v1); (b) the no-memory false-alarm rate on the trust families is lower
   than on v1. If (a) fails for a model the lifetime families are reported as still unsound for it.
5. **The raw episode does not help.** IN - A0 reported with its interval; "harms" if the interval
   is wholly below zero.

A rule that fails is reported as failed. Nothing in 8c or 8d replaces a v1 number.

## 8e. A public benchmark (not fixed)

Candidates from a survey on 1 January 2027, none verified beyond their papers and dataset pages:
STALE (arXiv 2605.06527; 400 scenarios, all stale, judge-scored, 150k-token histories with evidence
session indices), LongMemEval oracle file (arXiv 2410.10813; 500 questions, judge-scored, 30
abstention items), and the paired stale-constraint scenario of arXiv 2608.25553 (deterministic
scoring, one scenario family). No public set has both "memory applies" and "memory does not apply"
twins with a short context. The choice, the conditions, the judge and the rules are to be written
in this section before any call.

## Also run with the same script

Experiment 7b on Kimi K3.1: the action calls that stopped at 672 of 1,080, then the gate analysis.
Rules are those of `research/exp7_design.md`; nothing is changed.

    export AWS_BEARER_TOKEN_BEDROCK=...
    bash bench/run_followup.sh            # or a subset: kimi7b 8c 8d
    python bench/analyse_exp8.py outputs/exp8c_*.jsonl outputs/exp8d_*.jsonl
