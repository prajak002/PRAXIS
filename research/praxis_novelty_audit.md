# PRAXIS novelty audit

Date: 2026-12-16. Based on five literature audits (raw notes in `raw/`, compiled in
`praxis_literature.md` and `praxis_related_work.csv`).

Reading depth is limited. Most records rest on abstract pages; pages were read through a
summarising fetch tool; long papers were cut at 100k characters; figures were not read. Every
number below is "as recorded" and must be checked against the PDF before it is cited.

The five audits disagree in 19 places, listed at the end of `praxis_literature.md`. The ones that
touch this document: "ToMA" refers to two different papers in different audits, so the id given
below needs checking; the audits disagree on whether Social World Models simulates every
candidate action or refines one; and ORGWorld's rules are "not hidden" by its abstract but
partly hidden by its full text.

## Verdict

**PRAXIS as written in the brief is not novel. One narrow gap survives the audit, and the
method half of the proposal is the part most likely to fail.**

## The five papers named in the brief

All exist. Corrections:

| Brief | What it is |
|---|---|
| AGENT benchmark | Shu et al., ICML 2021, arXiv 2102.12321. Correct |
| Commonsense in humans and LLMs, PNAS Nexus 2026 | Nguyen, Watts, Whiting, arXiv 2505.10309. The PNAS Nexus citation was seen in a search snippet only |
| AI Agents Are Sensitive to Nudges | Cherep et al., PNAS 2026. Preprint title "LLM Agents Are Hypersensitive to Nudges", arXiv 2505.11584 |
| LLMs outperform humans at estimating norms | Research Square preprint (2026). Peer-reviewed venue not verified |
| LLM-Enabled Social Agents | arXiv 2605.02335. A position paper with no experiments |

None of the five is the close competition.

## What is already done

| Claim in the brief | Status | Closest work |
|---|---|---|
| "Agents know but fail to act on it" | Established since 2023 | T4D / FaR (2310.03051); PrivacyLens (2409.00138); "Bridging the Gap between Theory of Mind and Action" (2612.14374, 9 Dec 2026) |
| Cheap or salient options override correct inferences | Reported | 2612.14374; the nudge-sensitivity paper |
| Explicit situation model, simulate the other party, then act | Done several times | Social World Models (2509.00559); AutoToM; Explore-Generate-Simulate (2311.00687); ToMA (2509.22887) |
| Update a model of others from few observations | Done | Hypothetical Minds (2407.07086); ToM-agent (2501.15355) |
| Ask only when the answer changes the decision | Done | value-of-information framework (2601.06407) |
| The decision rule | Textbook | interactive POMDPs (2005); Bayes-adaptive MDPs (2002); LLM versions exist (RAFA, ICML 2024; LLM posterior sampling, ICLR 2026) |
| Hidden organisational procedure where the obvious action fails | Done as benchmarks | ORGWorld (2612.04464, 2 Dec 2026); World of Workflows (2601.22130); MIRAGE/PATHWAYS; NormAct |
| Newcomer infers a hidden rule and transfers to held-out cases | Done for norms | NormGym (2611.08613) |
| Cheap applications, limited screening, applications never read | Formal theory exists | Arnosti, Johari & Kanoria, congestion in matching markets (2021) |
| Outsider infers an opaque institutional rule and best-responds | Done without LLMs | Strategic Classification in the Dark (ICML 2021); Sequential Strategic Screening (ICML 2023) |
| Counterfactual flexibility | Not a contribution | Any explicit-model method has it by construction |

## What the audits did not find

No single work combines all four of:

1. an LLM agent acting on an institution **from outside**;
2. an inferred model of the institution's **internal process** (stages, queues, screening, routing, attention capacity, parallel channels), as opposed to a model of individual minds;
3. action choice by predicted downstream outcome net of cost;
4. tested transfer to **unseen institutions** from zero to five observations.

Also not found: any applicant-side job-application benchmark, or benchmarks for research
collaboration or open-source contribution routes.

How weak this absence is: the queueing-games literature on strategic customers was seen in
snippets only; ORGWorld's appendices were not visible, so whether its rules vary across its
companies is unknown; 2026 work on when-to-ask is only partly covered. "Not found" after a day
of searching is not "does not exist". ORGWorld and the theory-of-mind-and-action paper both
appeared within the last two weeks, which says this area is moving fast.

## The gap, stated narrowly

> When the recipient is a process and not a person, does modelling individual minds suffice?
> Or are there situations where an agent with a correct model of every individual's beliefs and
> goals still chooses the wrong action, and only process variables (capacity, queue, routing,
> parallel channels) fix it?

This is a contrast that existing theory-of-mind methods are not built to pass and that existing
workflow benchmarks do not test from the outside. It is a benchmark-and-finding contribution
first. A method contribution is possible but unproven.

## Why the method claim is at risk

- No matched-budget evidence was found that structured scaffolds beat plain reasoning for strong
  models on social tasks. The general evidence recorded points the other way (plain reasoning with
  self-consistency often wins at equal compute; reasoning models gain little from prompting
  strategies; strict output formats can hurt).
- The two-call "infer, then act on the inference" pattern is already published (ToM-Guide, FaR).
- NormGym records a frontier model at 95.7% task success and 55.3% joint success, so a gap
  probably exists, but that paper already reports it for norms.
- Verbal situation models may not be what drives the choice. Any claim that the model "uses" its
  situation model needs an intervention test (edit the model, see whether the action changes).

## What the hiring literature supports

Solid, with caveats: referred applicants are hired far more often (observational, pre-2012);
marginal applications to crowded postings are largely wasted (one gig platform); cheap
AI-written text is discounted by employers (one freelance platform, not randomised).

No good evidence: cold outreach to recruiters, applying early, one-click applications
specifically, AI mass-applying on conventional job boards.

Consequence: a recruitment simulator can encode capacity and congestion with some empirical
support, but not the relative value of channels. The motivating LinkedIn intuition is plausible
and unproven. The brief already says not to assume any channel is superior; the evidence agrees.

## Changes this forces on the plan

1. Reposition from "pragmatic action intelligence" (too broad, already occupied) to
   **process-level recipient modelling by an outside agent**.
2. The benchmark must contain the contrast above: items solvable by individual-mind reasoning
   and items that need process variables, matched in surface form.
3. Baselines must include FaR, ToM-Guide, Social World Models and Explore-Generate-Simulate, not
   only ReAct and plain prompting. These are added to `praxis_first_deliverable.md`.
4. Recruitment stays as the motivating example. The domains with checkable ground truth
   (open-source contribution rules are written in repositories; support escalation paths are
   documented) should carry the evaluation.
5. Read in full before any writing: ORGWorld, 2612.14374, Social World Models, Arnosti et al.,
   Sequential Strategic Screening.

## Recommendation

Run Experiment 0 (see `praxis_first_deliverable.md`) before building anything. It costs a few
thousand short model calls and decides between three outcomes: no gap, a gap closed by a
one-sentence hint, or a gap that needs a method. Only the third justifies PRAXIS as an algorithm.
The honest prior is that the second is most likely.

## Addendum, 2026-12-16: abstention literature missed by the first audit

Found by web search after Experiment 0. Search summaries only, not read in full.

- AgentAbstain (arXiv 2607.10059, NeurIPS 2026): 263 paired should-act / should-abstain tasks,
  17 models; best paired accuracy reported as 59.5%.
- Coding Agents Don't Know When to Act (arXiv 2605.07769, ICML 2026): action bias on tasks
  needing no change; instruction wording matters, thinking effort does not.
- To Call or Not to Call (arXiv 2605.18882), Model-Adaptive Tool Necessity (arXiv 2605.14038):
  over-calling and a knowing-doing gap in tool use.

Consequence: the wording / do-nothing result of Experiment 0 is a replication, not a contribution.

## Addendum 2, 2026-12-16: "experience applicability" framing (CONTEXT)

Checked by web search; search summaries only, not read in full.

- When Does Agent Memory Transfer? (NeurIPS 2026): a lexically closer memory naming the wrong action
  harms; similarity scores and an LLM judge do not predict harm.
- The Compliance Trap / MemTrapBench (arXiv 2607.10608): agents follow task-wrong experience.
- STALE (arXiv 2605.06527): do agents notice a memory is no longer valid without explicit contradiction.
- Memory Transfer Learning (arXiv 2604.14004), experience-following (arXiv 2505.16067),
  GLOVE (arXiv 2601.19249), PACMI (arXiv 2610.05732), DejaVuBench (arXiv 2612.10884).

Consequence: "agents misapply past experience to similar-looking situations" is an active, crowded
2026 topic with benchmarks. Our own Experiment 1 IN condition shows the same effect (twin-a accuracy
73.9 -> 46.7 on 32B after one same-domain episode). Reuse/adapt/verify/reject over stored experience
overlaps with validity-state methods (PACMI, GLOVE) and with the EpiRepair audit.
