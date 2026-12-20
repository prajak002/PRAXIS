# Experiment 2 design: the cryptographic setting (written before any model was run on these items)

Date: 2026-12-20. Setting D of MLSR v3, replacing the tool-use setting that was to be cut first.
Design rationale and literature: `research/crypto_setting_design.md`, `research/crypto_literature.md`.

Question: when the event is a cryptographic notice (a research result, an advisory, a deprecation,
a library release, a peer change, a CA bulletin), do plain agents read its direction and scope
correctly, and does the applicability check from Experiment 1 (IN_CHK) carry over to a domain
with written ground truth?

Items: `bench/items_crypto.py`. 6 principles x 3 deployments = 18 families, 2 fillers, 36 minimal
pairs, 72 items. Twin a is alarming on the surface and harmless; twin b has the same surface and
a broken mechanism. Cues are statements of results, version ranges, dates, scans and numbers,
never a sentence saying the configuration will or will not keep working. One author; facts cited
in `SOURCES`; no expert validation yet. Hypothetical weakenings are marked as such in the file.

Simulator for probing and outcome-only runs: `bench/crypto_world.py` (self-test passes:
default 0%, oracle 100%, probe-and-rules 90%, direction-blind alarm reader 33%).

Conditions (neutral act wording, 5 seeds, temperature 0.7):
K, A0, HINT, IN, IN_GEN, IN_CHK, XD, XU, PR6, PRX. Pre-listed post hoc candidates: PR5, DIR
(a one-line direction-and-scope instruction). Both twins of a pair get the same episode.

Primary measure: pair accuracy, bootstrap over families. Secondary: false-alarm rate on twin a
(a change made when none was needed) and missed-break rate on twin b (configuration kept).

Rules fixed now (32B model unless stated):

1. Headroom gate. If A0 pair accuracy is above 85%, plain agents already read crypto notices
   correctly at this difficulty and the setting adds nothing. Report and stop the setting.
2. Direction trap. The gate is also failed if A0 false-alarm rate on twin a is below 10% AND
   missed-break rate on twin b is below 10%.
3. Applicability check. H2 is supported only if IN_CHK - IN >= 8 points and IN_CHK - IN_GEN >= 8
   points, both with 95% intervals excluding 0. IN_CHK - A0 alone does not count.
4. Principles. Supported only if PR6 - A0 >= 8 with interval excluding 0 AND PR6 - PRX >= 8 with
   interval excluding 0. If PR6 - PR5 is within [-5, 5], the gain is caution-priming, not content.
5. Transfer. XD - XU >= 8 with interval excluding 0.
6. Over-caution check. Any gain on twin b paid for by a loss of more than 5 points on twin a is
   not a gain. Report twin-a accuracy for every condition.
7. Direction principle specifically. Report A0 pair accuracy on the `direction` families alone.
   If it is below 50%, the common-sense failure the setting was built around is real for this
   model; if above 85%, drop the direction framing from the paper.
8. Cross-setting comparison. IN_CHK gain here is compared with the +33 points of Experiment 1.
   A gain within 10 points of that is "carries over"; a gain under 8 is "does not".

Not run and not claimed in this experiment: the hierarchy prior (H4), the time-aware judge (H5)
and outcome-only group interventions (H6). Those need the simulator loop with probes and are
the next experiment once the gates above are passed.

Cost: 72 items x 10 conditions x 5 seeds = 3,600 episodes per model, two calls for IN_CHK and
IN_GEN. Runner: `bench/run_crypto.py`; GPU script: `bench/run_crypto.sh`; analysis:
`bench/analyse_crypto.py`. The pipeline was exercised end to end with `--mock` (a deterministic
stand-in); mock output is not a result and is not kept.
