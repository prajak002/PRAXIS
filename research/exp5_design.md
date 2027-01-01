# Experiment 5 design: an energy-based applicability module (written 2026-12-31, before any run)

Question, from the proposal sent to the supervisor: can a Boltzmann machine or another
energy-based model, placed between "the agent has read the evidence" and "the agent acts",
reduce false alarms and missed breaks, and which form (pairwise Boltzmann machine, RBM,
higher-order energy) is the right one?

What the earlier experiments already say about where such a module can help:

- The 7B model probes the right source 73% of the time and scores 21% of pairs. Its limit is the
  step from reading to action. A module that takes over that step has room.
- The "unknown" branch helps one model and hurts three. The trade between false alarms and
  missed breaks is set by prompt wording and by each model's habit. A module with one explicit
  threshold would set it in one place.
- A module cannot create evidence. If the reading is wrong or absent, no energy function fixes
  it. This bounds every claim below.

## The module

**Task-level compression.** An episode is reduced to a 20-symbol code: six condition verdicts
(holds +1, fails -1, unknown 0), the event's source kind (one of six), the action taken (one of
seven; `wait` has no outcome), plus the outcome bit (pass or fail). Nothing else of the trajectory
is kept. Memory is K learned prototype codes, not the episodes.

**Energy.** E(x, y) = - sum over prototypes k of F(w_k . x + b_k + y u_k), with x the code and
y the outcome. p(pass | x) follows from the two energies. Trained on outcome-only data: codes
and pass or fail, never the hidden conditions. Forms compared, same K, same training:

| name | F | what it is |
| --- | --- | --- |
| BM | none; logit linear in x | fully visible pairwise Boltzmann machine |
| RBM | softplus | RBM with hidden units summed out (its free energy) |
| DAM2, DAM3 | rectified z^2, z^3 | dense associative memory, low order |
| DAM4 | rectified z^4 | quartic interaction energy (Krotov and Hopfield 2016, n = 4) |
| kNN | none | retrieval: the 5 nearest stored episodes with the same action vote |

"Quartic activation energy" is read as two things, tested separately: the quartic interaction
F(z) = z^4 above (5a), and a quartic double-well potential over the keep/change decision whose
barrier is the activation energy needed to leave the current state (5b, 5e).

**Decision.** Expected utility of each action from p(pass) and the simulator's public costs.
The agent leaves the default only if the best alternative beats it by more than a barrier B.
Probe choice: among unread sources, the one whose two possible verdicts lead to different
decisions and move the default's utility most; if no source can change the decision, act.

## Runs (no language model; simulator constants from `bench/crypto_world.py`)

Training world: one event per episode, its mechanism broken with probability 0.5; behaviour
policy probes 0 to 3 sources and takes a uniformly random action. Reader noise: a verdict is
flipped with probability rho, the source does not load with probability 0.10, and the reader
abstains ("unknown") with probability u. Test: 500 pairs per mechanism, budget 3, five training
seeds, intervals over seeds. Default setting: N = 1000 training episodes, K = 16, rho = 0.1,
signal wrong 20%, u = 0, B = 0.

- 5a. Forms and sample efficiency: N in {100, 300, 1000, 3000, 10000}, all forms, two probe
  modes (fixed: signalled source first; energy: chosen by the model).
- 5b. Barrier: u = 0.3, B swept from 0 to 0.6; false alarms and missed breaks at each B, next
  to the two hard rules (unknown means keep; unknown means change).
- 5c. Compression: K in {2, 4, 8, 16, 32, 64} for DAM4 against kNN over all N episodes.
- 5d. Replay on logged episodes: for every sandbox episode of the 32B and 7B models, rebuild the
  probe texts the model saw, read them with the simulator's fixed reader, and let the decision
  layer choose the action from the model's own probes. This is an upper bound with perfect
  reading; it is not a result for the module with a language model reading.
- 5e. Flip-back stream: one condition breaks and returns (hazard 0.03 per step, 400 steps,
  rho = 0.2). Double-well dynamics on the decision variable against a memoryless rule, a moving
  average, a moving average with hysteresis, and the exact hidden-Markov filter. Free parameters
  of each are tuned on separate seeds.

## Rules

1. Order matters: DAM4 beats BM by at least 10 pair points at the default setting, interval
   excluding 0. (BM's logit is additive in conditions and action, so it cannot bind a failed
   condition to its repair; this rule is a sanity check, not a finding.)
2. Quartic earns its place: DAM4 beats both RBM and DAM2 by at least 5 points at N = 1000,
   interval excluding 0, in the fixed probe mode. If not, the claim "quartic" is dropped and the
   recommendation is the simplest hidden-unit form that ties.
3. Not just retrieval: DAM4 (K = 16) beats kNN over all N episodes by at least 5 points at
   N = 1000.
4. Barrier is the unknown branch: at u = 0.3, false alarms fall and missed breaks rise
   monotonically in B, and the sweep reaches within 5 points of each hard rule's (false alarm,
   missed break) pair.
5. Compression: K = 8 is within 3 points of K = 64.
6. Headroom: on the 7B SIGNAL episodes, the replayed decision layer is at least 20 pair points
   above the model's own actions. On 32B SIGNAL it is reported without a rule.
7. Double well: fewer state changes per true flip than the memoryless rule and accuracy at least
   5 points higher; and accuracy not more than 2 points below the moving average with hysteresis.
   If the second half fails, the double well is reported as equivalent to a simpler filter.

## The test with a language model (to run when Bedrock access arrives; rules fixed now)

Condition EBM in `bench/run_sandbox.py`: the model only reads each probe text into holds, fails
or unknown; the module picks probes and the action. Same items and seeds as SIGNAL.

8. EBM beats SIGNAL by at least 8 pair points with an interval excluding 0 on at least two
   models, with false alarms on twin a not above 5%.
9. On the smallest model run, EBM is at least 20 points above SIGNAL.
10. Lifetime pairs are reported both included and excluded; the verdict uses the included number.

Verdict: the module enters the paper as a method only if rules 3 and 8 pass. If only the
simulation rules pass, it is reported as a simulation result.

## Amendment, 2026-12-31, written after 5d, 5e and a first look at 5a

What had been seen when this was written: 5d and 5e as designed; and a diagnostic of 5a on one
seed showing that the slot-coded forms (RBM, DAM2, DAM4, kNN) score 17 to 31 pair points at
B = 0 even with 10,000 episodes, and about 63 at B = 0.3, level with the fixed rule (59). After
that diagnostic one training change was made for every form: a fifth of the episodes is held out
and the parameters with the lowest held-out loss are kept. Rules 1 to 10 are unchanged and are
scored as written.

Two additions, neither run when this was written.

**5f. Knowledge-graph infusion.** The slot code learns each condition separately. The graph code
(`encode_kg`) uses one typed edge from the chosen action to each condition (depends_on or
repairs), labelled with the condition's verdict and whether the event's source evidences it, and
counts edges by label: 12 numbers shared by all mechanisms. The graph gives which action repairs
which condition (the same knowledge the fixed rule and the WARRANT prompt have); it does not give
the outcome rule, the noise rates or the utilities. Forms: kg-bm (energy additive over edges),
kg-rbm, kg-dam4. N in {30, 100, 300, 1000, 3000}. Zero-shot: train on events about five
mechanisms (N = 1000), test on pairs of the sixth, each mechanism held out once.

11. The graph code beats the slot code: kg-dam4 minus dam4 at N = 1000 is at least 10 pair
    points, interval excluding 0.
12. Zero-shot: on the held-out mechanism, kg-dam4 is within 10 points of its own score on the
    seen mechanisms, and dam4 is below 10 points.
13. If kg-bm is within 3 points of kg-dam4 at N = 1000, hidden units and the quartic are dropped
    and the additive edge energy is the recommended form.

**5g. Federated training.** Six sites, 200 episodes each, site s sees only events about
mechanisms s and s+1. Compared: each site alone (mean over sites, tested on all six mechanisms),
federated averaging of the parameters (10 rounds of 200 local steps, no episode leaves a site),
and one model on the pooled 1,200 episodes. Forms: kg-dam4 and dam4.

14. For kg-dam4, federated averaging is at least 10 points above the sites alone and within 5 of
    pooled. dam4 is reported without a rule.

**Alignment reading of the language-model test (added 2026-12-31, before any language-model run).**
Whether an agent acts or holds under uncertainty is a preference of whoever deploys it, and in
Experiments 2 and 3 it was set by each model's habit instead: the same instruction moved four
models in opposite directions. The module puts that preference in one number, the barrier B.

15. Across the models run, the spread (max minus min) of the false-alarm rate on twin a and of the
    missed-break rate on twin b is at most half as large under EBM as under SIGNAL. If so, the
    operating point follows the setting and not the model.
