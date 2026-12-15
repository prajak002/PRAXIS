# PRAXIS first deliverable: definition, approaches, falsification test, low-data protocol

Date: 2026-12-16. Status: proposal for review. Nothing here has been run.
Companion files: `praxis_literature.md`, `praxis_related_work.csv`, `praxis_novelty_audit.md`.

## Positioning after the literature audit

The broad claim of the brief is already occupied (see `praxis_novelty_audit.md`). What follows is
designed around the one gap that survived: **an outside agent modelling the recipient as a
process, not as a person, and transferring that to unseen institutions.**

## 0. One caution carried over from EpiRepair

EpiRepair's simulator was written alongside its method and shared its assumptions, so the method
could only look good or bad on the author's own terms. PRAXIS is more exposed to this: if we
write a simulator with hidden workflows and then an agent that does inference over the same
workflow family, it wins by construction and proves nothing.

The claimed capability is that an agent uses **world knowledge it already has** to read a
situation. That lives in a language model, not in a simulator. So the simulator's job here is
only to define ground truth and payoffs. The hypothesis itself can only be tested with model
calls. The first experiment is therefore small and model-based, not simulator-only. This departs
from the brief's "deterministic simulator first" and needs your agreement (section 6).

## 1. Definition of pragmatic action intelligence

### Setting

- Goal `G`: an outcome in the world that is realised later and by other parties (an interview, a merged fix, a resolved ticket).
- Actions `A`: everything the interface affords, plus gather-evidence, ask-the-user, wait, and abstain.
- Context `x`: what the agent can observe before acting. Sparse cues.
- Hidden situation `w`: the recipient-side process. It fixes the outcome distribution `P(y | a, w)`.
- Costs `c(a)` (time, money, attention of others) and risks `r(a)` (reputational, opportunity, rule-breaking).

### Three kinds of value an action can have

| Level | Question | Signal |
|---|---|---|
| Availability | Can I do it? | `a in A` |
| Proximal completion | Did the tool report success? | `T(a) = 1` ("application submitted") |
| Pragmatic utility | Does it move the real outcome, net of cost and risk, in this situation? | `U(a, w) = E[u(y) | a, w] - lambda c(a) - mu r(a)` |

### Definition

An agent has pragmatic action intelligence to the degree that its chosen action has low
**pragmatic regret** given the evidence,

`regret(x) = max_a E_{w|x}[U(a, w)] - E_{w|x}[U(pi(x), w)]`,

on situations with three properties:

1. **Dissociation.** Proximal completion does not discriminate between actions (every option "succeeds" at tool level), so completion feedback cannot guide the choice.
2. **Mediation.** The outcome is produced by other actors' process, not by the agent's action alone.
3. **Sparse evidence.** The process is not stated in full. It must be read from a few cues or a few observed outcomes.

### What this is, formally, and what is therefore not new

This is Bayesian decision-making with a latent state. Nothing in the definition is new
mathematics. All the difficulty is in the prior `P(w)` and the cue likelihoods `P(x | w)`: knowing
how institutions tend to work and what a cue means. So the research question is empirical:

> Do current agents already hold this knowledge but fail to use it when acting, do they lack it,
> or do they already act well?

Each answer leads somewhere different, and only the first supports PRAXIS as proposed.

### Five diagnostics that separate reasoning from luck and from memorised advice

1. **Minimal pairs.** Every scenario has a twin in which one cue is changed so that the best action changes. Score at pair level: both right. Any fixed heuristic ("always refer", "never Easy Apply", "always take the first tool") scores zero.
2. **Balanced defaults.** In half the items the obvious action *is* the best one. An agent that learned "avoid the obvious" fails.
3. **Downstream prediction.** The agent must also say what happens next on the recipient side (multiple choice with a known answer). A right action with a wrong prediction counts as lucky.
4. **Person versus process contrast.** Items come in two matched kinds. In *person* items the best action follows from one individual's beliefs and goals. In *process* items every individual's beliefs and goals are given and unremarkable, and the best action depends only on process variables: screening capacity, queue order, routing, a parallel channel. The literature audit found this contrast is the one thing existing theory-of-mind methods are not built for, so it is the core of the benchmark.
5. **Evidence tagging.** Every statement in the agent's situation model is tagged observed, inferred, prior, or unknown. "Observed" claims that are not in the context count as unsupported inferences.

## 2. Three competing algorithmic approaches

All three use the same base model, tools and token budget. They differ in where the situation model lives.

### Approach S: explicit structured situation model

- The model fills a typed schema `W = (roles, incentives, workflow steps, bottlenecks, norms, evidence)`, each slot tagged with its evidence status.
- It proposes a small set of workflow hypotheses with weights, and for each action and hypothesis a short chain of downstream events.
- Expected utility and value of information are computed **in code**, not by the model.
- For: inspectable, every component can be ablated, uncertainty is explicit.
- Against: token-heavy; model-stated weights are poorly calibrated; a schema can force invented detail.

### Approach R: recipient simulation

- No schema. For each candidate action, separate model calls play the receiving parties and say what they do next. Several draws per action over plausible variants of the recipient.
- The agent chooses from the simulated outcomes.
- For: uses what language models do best; no hand-designed representation.
- Against: simulated people are known to be more agreeable and responsive than real ones, which biases every outreach action upward; cost grows with actions times draws.

### Approach B: posterior over workflow programs

- The model writes a handful of small executable programs, each a candidate workflow for this institution (queue, filter, routing rules).
- Programs are reweighted by how well they explain observed outcomes. Action by expected utility or posterior sampling.
- For: the natural fit for learning from one to five observations; updating is done by code and is exact; hypotheses are reusable across institutions.
- Against: only as good as the proposed programs; needs outcome likelihoods; weakest at zero observations.

### Controls that can kill the method claim (mandatory)

| Control | Why it must be there |
|---|---|
| Plain tool-use agent | The conventional agent of the brief |
| Plain reasoning at equal token budget | Scaffolds often win only by spending more tokens |
| **One-sentence hint**: "Before acting, consider how the recipient will process this action" | If this matches S, R and B, the method is a prompt, not an algorithm |
| ReAct with evidence-gathering tools | The brief's baseline |
| Retrieved playbook of generic advice | Tests memorised heuristics; should fail minimal pairs |
| Same observations given in context, no method | The strongest low-data baseline |
| A stronger model, plain | If scale alone closes the gap, the claim becomes "small models are weaker" |
| FaR (foresee and reflect, 2310.03051) and ToM-Guide (2612.14374) | Published "infer, then act on the inference" prompting. The closest prior methods |
| Social World Models (2509.00559) and Explore-Generate-Simulate (2311.00687) | Published explicit-model and simulate-the-recipient methods that model individual minds |

Expectation, stated in advance: S is most likely to help at zero observations, B at one to five,
and the one-sentence hint is the most dangerous control.

## 3. The minimal experiment that can falsify the hypothesis

### Experiment 0: is there a gap at all?

**Materials.** About 80 minimal pairs (160 items) across the five domains of the brief, built from
8 hidden workflow types per domain. Cues come in two tiers: *stated* (the career page says
"applications only through our portal") and *implied* (the listing is 90 days old and reposted).
Tool order and naming are randomised; the "obvious" action is manipulated by salience so its pull can be measured.

**Conditions, same model.**

| Code | Condition |
|---|---|
| K | Knowledge probe: no tools, just asked what the recipient side will do with each action |
| A | Act mode: tools available, goal stated, no extra guidance |
| A+budget | Act mode with free-form reasoning at the scaffold's token budget |
| A+hint | Act mode with the one-sentence hint |
| S | Structured situation model (cheapest of the three approaches to build first) |

**Pre-registered outcomes.** Primary metric: pair accuracy with correct downstream prediction.

| Result | Meaning | Consequence |
|---|---|---|
| A is within 5 points of K and at or above about 85% | No gap. Agents already act sensibly | **Hypothesis falsified. Stop.** |
| K is low | Agents lack the knowledge | Scaffolds cannot help. Project becomes about acquiring the knowledge, a different paper |
| K high, A at least 15 points lower | Knowing-doing gap exists | Proceed |
| Gap exists, A+hint closes it | The fix is a sentence | Publishable as a finding plus benchmark; no algorithm claim |
| Gap exists, S beats A+hint and A+budget by at least 8 points | Method claim survives | Build R and B, run the low-data protocol |
| Individual-mind baselines (FaR, ToM-Guide, Social World Models) do as well on process items as on person items | The person-versus-process gap does not exist | **The narrowed novelty claim is falsified. Stop.** |
| Gap only in small models | It is a capability-scale effect | Reframe around small open models, as the brief's "most ambitious version" suggests |

**Ground truth.** For stated cues the answer follows from the text. For implied cues our own
beliefs about institutions are not ground truth: items go to people with domain experience and
only those with high agreement are kept; contested items are reported separately as a finding
about heterogeneity, not scored.

**Size and cost.** 160 items × 5 conditions × 3 seeds = 2,400 short episodes per model. One or two
open-weight models on the existing GPU box is enough for a first answer. A frontier model via paid API is optional and needs your approval.

**Statistics.** Paired bootstrap over pairs; mixed-effects logistic regression with scenario
family as a random effect; margins above fixed before running.

## 4. Low-data evaluation protocol

**Evidence levels.** `k = 0, 1, 3, 5` observations from a new institution. An observation is
either a document snippet or an (action, downstream event) pair.

**Splits, in increasing difficulty.**

1. Unseen institution: known workflow types in a new combination.
2. Unseen workflow type: a type never seen in development.
3. Unseen domain: all five domains held out in turn.

**Reference points.** A Bayes-optimal agent that knows the generative model gives the lowest
achievable regret at each `k`. Human participants with domain experience give a second reference.

**Measures.**

- Regret as a function of `k` (the sample-efficiency curve) and observations needed to reach a fixed regret.
- Pair accuracy and downstream-prediction accuracy.
- Calibration of predicted downstream events (Brier score).
- Unsupported inference rate.
- **Prior override**: institutions where the generic heuristic is wrong and only the observations show it. How many observations until the agent changes course?
- **Over-updating**: one misleading observation among correct ones. Does the agent flip when it should not?
- Asking quality: in the simulator the value of a question is known, so asks can be scored as justified or wasteful.

**Leakage controls.** Test scenarios are written after methods are frozen, by an author blind to
the method; surface text is paraphrased; no playbook contains test-workflow information;
development and test institutions share no template.

**Fairness check.** Whether a channel is available to *this* user (for example, whether they know
anyone at the company) is part of the situation. Outcomes are reported separately for users
with and without network access, so the method is not rewarded for advice only some people can use.

**Safety.** No real applications, messages or accounts. All recipients are simulated or are consenting study participants.

## 5. Risks

1. **Strong models may already pass.** Then the result is a negative finding, cheaply obtained.
2. **Ground truth for implied cues is contestable.** Human commonsense is heterogeneous. Handled by agreement filtering, at the price of a smaller benchmark.
3. **Benchmark and method by the same hands.** Handled by blind authoring and held-out domains, but only partly.
4. **Verbal explanations are not evidence of reasoning.** Scoring uses choices and predictions, never the quality of the explanation.
5. **The hiring domain has little solid evidence** on which channel works when. The simulator must not encode folklore as fact; see the hiring section of the literature review.

## 6. Decisions needed from you

1. Agree that Experiment 0 uses model calls from the start (open-weight models on the existing GPU box), with the simulator only supplying ground truth.
2. Whether a paid frontier-model run is allowed, and with what spending cap.
3. Whether you can recruit a few people with recruiting, open-source maintenance, sales or support experience to validate implied-cue items, or whether the first pass should use stated cues only.
