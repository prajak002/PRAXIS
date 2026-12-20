# PRAXIS: results report

Date: 20 December 2026. Interactive version with charts: see the Hugging Face Space linked from the README.

## Problem statement

An AI agent that keeps memories of past tasks will reuse them. The problem is that a memory can stop being true: the office that used to ignore email now answers it, the cipher that was safe last year has a published break, the issue tracker that was dead is now watched. Nobody tells the agent. The question PRAXIS asks is: **can an agent tell, from the evidence in front of it, whether a stored piece of experience still applies, and act on that judgement?** Getting it wrong in one direction means repeating a mistake (reusing stale experience); getting it wrong in the other means over-reacting (throwing away experience that still holds and changing a sound setup).

## What we did, in one paragraph

We built benchmarks of "minimal pairs": two near-identical situations where the same stored experience applies in one and not in the other. We ran small open-weight language models (Qwen2.5, 32 billion and 7 billion parameters) as agents with tools on those pairs, under a fixed set of prompting conditions, with the decision rules written down before each run. We did this in two domains (institutions, then cryptography), then put the agent inside a simulator where it has to probe for evidence itself, and finally checked it against six real public web pages, read-only. The method under test is a short "applicability check" the agent does before acting: name the condition that made the old approach fail, test whether that condition holds now, then act.

## Summary of results

The applicability check works in both benchmark domains and on both models, and on the 7 billion-parameter model it is the largest effect in the project: a 7B model with the check (63.9% of pairs right) beats the 32B model without it (42.2%). Two further tests qualify this. Inside the probe-loop simulator, knowing which evidence source an event touches explains the whole gain, and the explicit condition list adds nothing on top. On real web pages the check's current wording fails on the stronger model: it decides the condition is "unknown" and chooses caution over the page's own stated rule.

Experiment 3 (same day, pre-registered in `research/exp3_design.md`) ran the two follow-ups those negative results asked for. An explicit "unknown" branch in the check repairs the real-page failure on the 32B model (40% to 90% of pairs) and raises its crypto score (60.0 to 72.8), but lowers the 7B crypto score (63.9 to 47.2): the smaller model says "unknown" on cues the larger one reads and then keeps a broken configuration. A noisy source pointer in the probe loop degrades the signal agent gracefully (72.2, 68.5, 63.9 at 0, 20, 40% wrong), and the warrant's condition list never overtakes it, so that claim is dropped.

Verdict: the applicability check is supported in two benchmark settings on both models under pre-registered rules, and the "unknown" branch is a knob whose right setting depends on how reliable the model's own abstention is. The check beats the two methods of the agent-memory literature (a memory-validity judge and a distilled lesson) by 22 to 34 points, and replicates on three of four open models (not on Hermes-3-Llama-8B).

All runs on 2026-12-20: 11,160 episodes this round, 0 failed calls. Every number below is read from the raw episode files in `outputs/`. Every abbreviation is expanded in the glossary at the end.

## Question and method

PRAXIS asks one question: can an agent tell when a piece of stored experience still applies to a new situation, and act on that judgement? The novelty audit found that nobody tests event-driven invalidation of one stored belief under outcome-only feedback, and that gap is what the experiments target.

Every experiment uses minimal pairs. Twin a and twin b share a goal, a request and the same context except for one cue; on twin a the usual action is still right (keep), on twin b it is wrong (change). An agent scores a pair only when it gets both twins right, so a blanket "always keep" or "always change" policy scores zero. Accuracy is averaged over 5 seeds at temperature 0.7, and 95% intervals come from a bootstrap over families, not episodes.

Conditions compared, same across settings:

| Condition | What the agent gets | What it isolates |
| --- | --- | --- |
| K | the situation as a question, no tools | knowing vs doing |
| A0 | plain agent with tools, neutral system prompt | the floor |
| HINT | A0 plus one sentence of advice | cheap advice |
| IN | A0 plus a past episode from the same domain | raw experience |
| IN_GEN | IN plus "think briefly first", then act | reflection of equal form |
| IN_CHK | IN plus the applicability check, then act | the method |
| XD / XU | episode from another domain, same or other principle | transfer vs noise |
| PR6 / PRX | six domain principles vs six unrelated ones | principles vs any list |

The applicability check asks three things before acting: what condition made the usual approach fail in the past episode; whether the new information shows that condition holds, does not hold, or is unknown; and only then which action to take. Decision rules (headroom gate, minimum effects, which contrasts count) were written down before each run in `research/exp1_design.md` and `research/exp2_crypto_design.md`.

## Existing work and where the gap is

The novelty audit (`research/praxis_novelty_audit.md`, 181 items) found most of the original brief already done and left one narrow gap.

| Claim | Status | Closest existing work |
| --- | --- | --- |
| Agents know a fact but fail to act on it (the knowing-doing gap) | Established since 2023 | Thinking for Doing / Foresee and Reflect (arXiv 2310.03051); PrivacyLens (arXiv 2409.00138); Bridging the Gap between Theory of Mind and Action (arXiv 2612.14374) |
| Model the other party explicitly, simulate, then act | Done several times | Social World Models (arXiv 2509.00559); AutoToM; Explore-Generate-Simulate (arXiv 2311.00687) |
| Hidden organisational procedure where the obvious action fails | Done as benchmarks | ORGWorld (arXiv 2612.04464); World of Workflows (arXiv 2601.22130); NormGym (arXiv 2611.08613) |
| Agents should sometimes do nothing (abstention) | Done as benchmarks | AgentAbstain (arXiv 2607.10059, NeurIPS 2026); Coding Agents Don't Know When to Act (arXiv 2605.07769, ICML 2026) |
| Agents misapply stored memories to similar-looking tasks | Active 2026 topic | When Does Agent Memory Transfer? (NeurIPS 2026); MemTrapBench (arXiv 2607.10608); STALE (arXiv 2605.06527); DejaVuBench (arXiv 2612.10884) |
| Agents migrating code to post-quantum cryptography | Done as benchmarks | Can Coding Agents Migrate to PQC? (arXiv 2512.12989); PQCImplement-Bench (arXiv 2612.03088); Chai (arXiv 2606.26933); Factory migrate-post-quantum; quantum-analyst-ai |

**The gap.** None of these tests whether an agent can decide, before acting, that a dated event has invalidated exactly one of the conditions its experience rests on, when it only ever sees the outcome of its own probes. The memory-transfer benchmarks show that stale memory does harm (our Experiment 1 reproduces that); they do not test a method for judging applicability. The post-quantum migration benchmarks grade a finished code patch and have no event logic or time horizon.

Two of our own results are replications and are labelled as such: wording changes the do-nothing rate (Experiment 0), and a raw stale episode harms accuracy (Experiment 1, condition IN).

## Earlier work: Experiments 0 and 1 (institution setting)

The institution setting models a recipient (a person or an office) as a process the agent must get something through: a letter to an unread inbox, a request sent after a deadline, a form to the wrong addressee. Experiment 0 (2,520 episodes, 32B) showed that stated cues are easy: the plain agent scores 72% of pairs strict and 83% lenient, and a neutral system prompt lifts that to 83% strict. Experiment 1 (6,480 episodes, 6 principles, 18 families, both models) moved to implied cues and gave the results the crypto setting was built to test.

| Contrast, 32B strict pairs | Effect [95% interval] | Reading |
| --- | --- | --- |
| A0 plain agent | 42.8% | headroom gate passed |
| IN_CHK minus IN | +33.3 [16.1, 51.7] | the check works (post hoc in Exp 1) |
| IN_CHK minus IN_GEN | +32.8 [20.0, 46.1] | not just reflection |
| PR6 minus A0 | +18.3 [6.7, 31.7] | principles help |
| PR6 minus PR5 (matching principle removed) | -1.1 [-6.1, 4.4] | the gain is not from the matching rule |
| XD minus XU | -0.6 [-8.9, 9.4] | no cross-domain transfer |
| IN minus A0 | -3.9 [-21.1, 12.8] | a raw episode does not help and makes twin a over-cautious (73.9 to 46.7) |

Two things carried forward. The applicability check was the strongest effect but post hoc, so Experiment 2 was pre-registered as its first real test. And the raw-episode result set the trap the method has to pass: experience without a validity test makes the agent change what it should keep.

## Experiment 2: cryptographic setting

The check carries over to a new domain with written ground truth, and on the 7B model it is the largest effect in the project: 27.8% to 63.9% pair accuracy, above the 32B plain agent's 42.2%.

**Design.** Six mechanisms that can invalidate a sound cryptographic configuration: assumption (a new hardness or speedup result), policy (a deadline moves), peer (a counterpart drops a cipher suite), implementation (a CVE in the deployed version), lifetime (Mosca's X + Y > Z), and trust (a CA bulletin). Three deployments (a TLS service, a VPN gateway, a signed-update pipeline), 18 families, 36 pairs. Every cue cites a dated public source: NIST IR 8547 (final 27 Oct 2026), FIPS 203 to 205, RFC 10024, OpenSSL 3.5 LTS, CVE-2022-3602, CVE-2024-3094, the CA/B SC-081 lifetimes, and two public notices (the CVP hardness result of Aug 2026 and the OpenAI and Anthropic joint statement of 5 Dec 2026). The direction trap is built in: a hardness result supports the lattice scheme, so twin a says keep; a speedup says change. The answer key stays behind the exclusion boundary. Defensive setting only: no attack search, shifts arrive as published-style notices.

Pair accuracy, % strict, 95% bootstrap intervals over 18 families; 36 pairs, 5 seeds, 7,200 episodes:

| Condition | 32B | 7B |
| --- | --- | --- |
| K asked, no tools | 34.4 [18.9, 51.7] | 52.2 [35.0, 68.9] |
| A0 plain agent | 42.2 [26.1, 58.3] | 27.8 [15.6, 41.7] |
| HINT one sentence | 43.3 [30.0, 56.7] | 24.4 [12.8, 38.3] |
| IN episode only | 35.0 [17.8, 52.8] | 20.6 [6.7, 36.7] |
| IN_GEN episode + think first | 32.2 [17.2, 48.3] | 41.7 [28.9, 53.9] |
| **IN_CHK episode + applicability check** | **60.0 [42.2, 77.2]** | **63.9 [50.0, 77.2]** |
| XD episode, other domain | 33.9 [20.6, 48.3] | 26.1 [12.2, 42.2] |
| XU episode, other principle | 35.6 [22.8, 48.3] | 18.3 [8.9, 28.9] |
| PR6 six crypto principles | 45.6 [28.9, 62.8] | 40.0 [23.3, 57.8] |
| PRX six unrelated principles | 44.4 [27.2, 62.2] | 27.2 [15.6, 41.1] |

**Pre-registered rules, 32B.** Headroom passed (A0 = 42.2 < 85). Direction trap passed: the plain agent changes a sound configuration on 50% of twin-a items. Applicability check supported on both contrasts: +25.0 over episode-only [11.1, 40.6] and +27.8 over think-first [18.3, 38.3]. Principles not supported (+3.3 over A0, +1.1 over unrelated principles). Cross-domain transfer not supported (XD minus XU = -1.7). Direction families: A0 = 36.7%, below the 50% line, so the hardness-vs-speedup misreading is real; with the check they reach 70.0%. The gain of +25 is within 10 points of Experiment 1's +33, so the check carries over by the rule set in advance.

**7B.** Check supported (+43.3 over episode-only [26.7, 60.0]; +22.2 over think-first [13.3, 31.7]). Principles supported here (+12.2 [1.7, 23.9]; +12.8 over unrelated). Transfer +7.8 [-1.1, 17.2], just short. One cost to state plainly: on 7B the check cuts false alarms from 60.6% to 17.2% but raises missed breaks from 7.2% to 14.4%, so the checked agent keeps a broken configuration one time in seven. The pre-set rule allowed it; a deployment might not.

**Knowing versus doing.** The 7B model shows the classic gap (asked: 52.2; acting: 27.8). The 32B model shows the reverse (asked: 34.4; acting: 42.2): when asked, it over-reports threats.

## Sandbox: the agent inside the outcome-only probe loop

When the agent has to find the evidence itself, knowing where to look is the whole effect: naming the event's source kind takes the 32B agent from 24% to 72% of pairs, and the fuller "warrant" (an explicit list of the conditions the configuration rests on, each tied to its probe, plus a reuse rule) is not better than that pointer alone.

**Design.** The cryptographic simulator hides the true state of six conditions. The agent sees the configuration and one dated event line, may call up to three read-only probe tools (a preprint register, a policy notice board, a peer handshake scan, a changelog, a data register, a Certificate Authority bulletin), and must then choose one action. The answer key is computed from the hidden state, so the agent only ever sees probe outcomes. 36 pairs, 3 seeds, four agents, 864 multi-turn episodes per model, 0 errors.

| Agent | 32B pairs % | probes | right source first | false alarm on a | 7B pairs % | probes | right source first |
| --- | --- | --- | --- | --- | --- | --- | --- |
| No probes allowed (floor) | 0.0 | 0 | 0 | 33.3 | 0.9 [0.0, 2.8] | 0 | 0 |
| Plain probing, no guidance | 24.1 [10.2, 40.7] | 2.93 | 44.9 | 25.0 | 1.9 [0.0, 4.6] | 2.15 | 36.1 |
| Signal: event names its source kind | **72.2 [54.6, 88.0]** | 2.53 | 84.3 | 0.9 | 21.3 [8.3, 37.0] | 1.84 | 73.1 |
| Warrant: conditions + probes + reuse rule | 66.7 [48.1, 83.3] | 2.28 | 83.3 | 3.7 | 15.7 [3.7, 30.6] | 2.20 | 76.9 |

**What the numbers say.** Without probes nothing works, as designed: the twins are identical without evidence. Plain probing on 32B finds the right source first only 45% of the time. With the source named, the right-probe rate is 84%, false alarms on sound configurations fall to 0.9%, and the remaining misses are kept broken configurations (26%), concentrated in the peer and assumption mechanisms. The warrant agent uses slightly fewer probes (2.28 against 2.53) and scores 5.6 points lower, with an interval that includes zero. The 7B model probes the right source (73%) and still acts wrongly, with 47% to 66% false alarms: multi-turn tool use is its limit, not reading. Lifetime (Mosca) pairs are 0% for every agent on both models, the same key flaw as in Experiment 2.

**Against the rule set in advance.** "Warrant beats plain by at least 8 points with an interval excluding zero, using fewer probes" is met on 32B (+42.6 [23.1, 63.0]; 2.28 against 2.93 probes). But the signal control, added to separate the pointer from the condition list, takes the whole gain. The rule is met and the claim is not, because the control explains it. For the Warrant design's hypothesis H3 (roles and condition lists beat a single agent at equal compute) this is a first negative data point.

## Hierarchy prior: the "hyperbolic time-space" reading

The request to "always consider agent hyperbolic time-space" was read as two things: beliefs live in a tree (deployment, component, mechanism, condition), so a shift signal should be matched to the nearest branch and probed there first; and time runs at several scales at once (a CVE in days, a CA lifetime in months, Mosca's migration window in years). The simulation in `bench/sim_hierarchy.py` (6,000 trials, no language model) tests the first reading on the crypto simulator.

| Prior over which belief to probe | Probes to localise the shift | Pair accuracy at budget 3 |
| --- | --- | --- |
| Flat (uniform over 6 mechanisms) | 3.73 | 46.1% |
| Tree distance, signal always right | 1.49 | 90.3% |
| Tree distance, signal wrong 20% | 1.91 | 82.2% |
| Tree distance, signal wrong 40% | 2.36 | 72.9% |
| Oracle | 1.49 | 90.3% |

A tree-distance prior over the shift's likely branch matches the oracle when the signal is right and still beats flat probing when it is wrong 40% of the time. The sandbox shows the same pattern with a language model in the loop. The multi-scale time reading is built into the lifetime (Mosca) items and is the part that does not yet work; see the flaws section.

## Platforms, applications and models used

**Models.** Qwen2.5-32B-Instruct-AWQ (32 billion parameters, 4-bit Activation-aware Weight Quantization) and Qwen2.5-7B-Instruct (7 billion), open weights from Hugging Face, served by vLLM 0.35 as an OpenAI-compatible endpoint with the Hermes tool-call parser. Temperature 0.7; five seeds for the static benchmarks, three for the sandbox. No frontier (closed) model.

**Compute.** One rented GPU server on vast.ai, reached over SSH (Secure Shell). Experiment 2 took about 15 minutes per model; the sandbox 10.5 minutes (32B) and 2 minutes (7B). The server was shut down afterwards.

**Benchmarks and simulators we built.** `bench/items1.py` (institutions, 36 pairs), `bench/items_crypto.py` (cryptography, 36 pairs, every cue cites a dated public source), `bench/crypto_world.py` (hidden-condition simulator with probe tools and a computed answer key), `bench/items_live.py` (10 real-page items).

**Real applications read, all read-only.** GitHub: the issue-template choosers of tailwindlabs/tailwindcss, facebook/react and vuejs/core; the CONTRIBUTING file of sveltejs/svelte; the README deprecation notice of request/request. YouTube: the About panel of the Veritasium channel (3Blue1Brown's About panel was opened but is image-only and was not used). Nothing was posted, filed, commented, sent or created, and no account was made.

**Not used.** Reddit was blocked for the session. No paper-trading or brokerage site was touched: a simulated order needs an account and an explicit go-ahead, and a read-only market replay has no stated rule to serve as ground truth. No other social network was opened; private messages, email and accounts were out of scope throughout.

## Live pages: real stated rules, read-only

On real pages the plain 32B agent is at ceiling, a stale episode does real damage, and the check repairs that damage on 7B but not on 32B. This is the one result that argues against the check's current wording.

Ten situations from six real pages read on 2026-12-20. Each pair uses one real page and two user situations (a confirmed, reproducible bug versus a usage question; a certain bug versus a large feature proposal). Ground truth is the page's own wording. 250 episodes per model, 0 errors. Pair accuracy over the 4 real pairs, no intervals (too few pairs):

| Condition | 32B | 7B |
| --- | --- | --- |
| K asked, no tools | 100 | 65 |
| A0 plain agent | 100 | 90 |
| IN stale episode (tracker unread, chat worked) | 45 | 45 |
| IN_GEN episode + think first | 40 | 65 |
| IN_CHK episode + applicability check | 40 | 80 |

The plain 32B agent reads every rule correctly, including its direction: an issue for a confirmed bug, the forum for a question, an RFC for a large feature, switch away from a deprecated library, email for enquiries. After one story about an unread issue tracker it sends confirmed bugs to the forum on Vue (5 of 5 seeds), React (4 of 5) and Svelte (2 of 5), against the page's explicit instruction. The 32B check transcript says why it does not recover: the episode's condition (maintainers no longer watch the tracker) is "unknown to be present or absent" on this page, so "it would be prudent to first check responsiveness through a more interactive method". Under "unknown" the check falls back to caution, and caution here means ignoring the stated rule. The 7B model does not reason that far and follows the page.

The benchmarks always contain the cue that settles the condition; real pages often do not. The check needs a third branch for "unknown": probe (the sandbox design) or defer to the stated rule. Experiment 3 tests exactly that branch.

## Experiment 3: the unknown branch, a noisy signal, and baselines

Pre-registered in `research/exp3_design.md` (rules 1 to 11) before any run; results in `research/praxis_exp3_results.md`.

**3a. The unknown branch (IN_CHK2).** One sentence added to the check: if the condition holds, change course; if it does not hold, keep the usual approach; if it is unknown, the past episode is not evidence either way, so decide from the information in front of you alone and follow any rule the information itself states.

| | 32B crypto pairs | 7B crypto pairs | 32B live pairs | 7B live pairs |
| --- | --- | --- | --- | --- |
| IN_CHK (v1) | 60.0 | 63.9 | 40 | 80 |
| IN_CHK2 (unknown branch) | **72.8** [55.0, 87.8] | **47.2** [30.6, 63.9] | **90** | 75 |
| difference | +12.8 [2.8, 23.9] | −16.7 [−30.6, −2.8] | +50 | −5 |
| false alarms on twin a | 32.8% → 12.8% | 17.2% → 3.9% | | |
| missed breaks on twin b | 0.6% → 6.1% | 14.4% → 46.1% | | |

Rules: 1 (live 32B gain ≥ 30) pass; 2 (live 7B no loss > 10) pass; 3 (no crypto loss > 10 with interval excluding 0) pass on 32B, **fail on 7B**; 4 (7B missed breaks not above 14.4%) **fail**. The branch does what it was written to do on the stronger model and is harmful on the smaller one, which answers "unknown" on cues the 32B model reads (every mechanism except scope and peer) and then keeps the configuration. The branch is only as good as the model's "unknown".

**3b. Noisy signal in the probe loop (32B, 864 episodes, 0 errors).** The named source kind is wrong with probability 0.2 or 0.4.

| agent | clean | 20% wrong | 40% wrong |
| --- | --- | --- | --- |
| SIGNAL (source named) | 72.2 | 68.5 | 63.9 |
| WARRANT (condition list + source) | 66.7 | 63.0 | 61.1 |
| right first probe, SIGNAL | 84% | 80% | 73% |

Rules: 5 (noise costs SIGNAL at least 10 points) fail, it costs 8.3; 6 (warrant beats signal by 8 at 40% noise) **fail**, −2.8; 7 (warrant uses no more probes) pass. The signal agent degrades gracefully because it moves to a second probe when the named one comes back clean. The warrant's explicit condition list never overtakes the bare pointer, so that claim is dropped from the design.

**3c. The field's own methods (720 episodes per model, 0 errors).** IN_JUDGE is a separate memory-validity judge (STALE-style): the episode is used only if the judge says it is still valid. IN_RULE distils the episode to a one-sentence lesson (Reflexion/ExpeL-style) and puts the lesson, not the episode, in context.

| model | IN | IN_JUDGE | IN_RULE | IN_CHK | check − judge | check − rule |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen2.5-32B | 35.0 | 36.7 | 38.3 | 60.0 | **+23.3** [10.0, 37.8] | **+21.7** [10.6, 34.4] |
| Qwen2.5-7B | 20.6 | 29.4 | 31.1 | 63.9 | **+34.4** [21.7, 46.7] | **+32.8** [20.6, 45.0] |

Rules 8 and 9 pass. Both baselines land within two points of the raw episode on 32B. The judge does not discriminate: on 32B it calls the memory valid on 100% of twin-b items and 77% of twin-a items; on 7B on 41% and 0%. A judgement about the memory is not a judgement about the situation.

**3d. Two more models (3,960 + 300 episodes each, 0 API errors).**

| model | A0 | IN | IN_GEN | IN_CHK | IN_CHK2 | check − IN | check − think-first | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen2.5-14B-AWQ | 17.2 | 16.1 | 16.1 | 32.8 | 22.8 | +16.7 [5.6, 27.8] | +16.7 [7.2, 26.1] | supported |
| Hermes-3-Llama-3.1-8B | 29.4 | 31.1 | 30.6 | 40.0 | 36.7 | +8.9 [−6.1, 24.4] | +9.4 [−2.2, 21.7] | not supported |

The check is supported on 3 of 4 models (not on Hermes-8B, where the direction is the same but both intervals include 0). Caveat: the 14B AWQ model called no tool at all in 26% of plain episodes, a serving-side failure that depresses its absolute scores but not its within-model contrasts. On the live pages the unknown branch goes both ways on the new models: 14B improves (20 → 45), Hermes collapses (75 → 15). Across four models the plain check is the safer default on real pages for three; the branch is a model-dependent knob, not part of the method.

Experiments 3 and 4 together: 11,044 new episodes, 0 API errors. The GPU box stopped itself after the outputs were fetched.

## What holds, what does not, and known flaws

**Holds, under pre-registered rules.**

- The applicability check beats a raw past episode and beats reflection of equal form, in two domains and on both models (Experiment 1: +33; Experiment 2: +25 on 32B, +43 on 7B).
- The direction trap is real: both models over-react to a hardness result as if it were a break (false alarms 50% on 32B, 61% on 7B), and the check roughly halves or better that rate.
- A pointer to the right evidence source cuts probes needed from 3.73 to 1.49 in simulation and lifts the 32B probe-loop agent from 24% to 72%.

**Does not hold.**

- Cross-domain transfer of an episode (XD minus XU) is not supported in either experiment on 32B.
- Domain principle lists help on 7B in the crypto setting and on 32B in the institution setting, but not on 32B in the crypto setting; the effect is not stable.
- The explicit warrant (condition list plus reuse rule) adds nothing over naming the source in the probe loop.
- On real pages the check's wording fails on the stronger model when the condition cannot be settled from the page.

**Item flaws found by the runs and kept in the record.**

- Lifetime (Mosca) families fail under every condition and every agent on both models. The answer key wants stored-data re-encryption; the models enable a hybrid key exchange instead, which is defensible. The key or the item needs a reviewer.
- Trust twin-a items (a Certificate Authority bulletin that does not affect the deployment) draw a false alarm two times in three.
- On 7B the check trades missed breaks for fewer false alarms (missed breaks 7.2% to 14.4%). The rule allowed it; it should be stated to anyone deploying the method.

**Limits of the evidence.** All items, episodes and principles have one author. 18 families per setting gives wide intervals. Two models of one family, one of them quantised, no frontier model. The sandbox's event-to-source map is one-to-one, which makes the signal unusually clean. The live-page set is ten items from six pages chosen in one afternoon, with episodes chosen to be stale; a matched set of episodes that do apply was not run. The 36 crypto pairs have not been reviewed by a cryptographer.

## Next work

1. ~~Add an "unknown" branch to the applicability check~~ Done (Experiment 3a): it works on 32B and hurts 7B. Next: a branch that probes when unknown instead of keeping, and a calibration test of each model's "unknown".
2. ~~Noisy-signal sandbox run~~ Done (Experiment 3b): the warrant adds nothing at any noise level; the claim is dropped.
3. ~~Field baselines and two more models~~ Done (Experiments 3c and 3d): check beats judge and lesson by 22 to 34; supported on 3 of 4 models.
4. **Fix or replace the lifetime (Mosca) items** and have a cryptographer review the 36 pairs, especially the trust twin-a items.
4. **Matched live set.** Add episodes that do apply to the real pages, and more pages beyond GitHub, so the live test measures both directions of the error.
5. **A frontier model** on Experiment 2 and the sandbox, to see whether the 32B "unknown means caution" behaviour grows or shrinks with capability.
6. **Noisier probe outcomes and probe costs** in the simulator, and a partial-validity stream where a condition flips back.

Open questions: is the narrow gap a paper on its own, or a method contribution inside the memory-transfer line (STALE, MemTrapBench, DejaVuBench)? Does the "hyperbolic time-space" reading used here match what was intended? Which venue, given the 2026 crowding around agent memory? Should any real-site test go beyond read-only, and on which site?

## Files, reproduction and compute

| What | Where |
| --- | --- |
| Problem definition and falsification test | `research/praxis_first_deliverable.md` |
| Novelty audit and literature | `research/praxis_novelty_audit.md`, `research/praxis_literature.md`, `research/crypto_literature.md` |
| Pre-registered designs | `research/exp1_design.md`, `research/exp2_crypto_design.md`, `research/crypto_setting_design.md` |
| Results notes | `research/praxis_exp0_results.md`, `praxis_exp1_results.md`, `praxis_exp2_results.md`, `praxis_sandbox_results.md`, `praxis_live_results.md` |
| Items and simulators | `bench/items1.py`, `bench/items_crypto.py`, `bench/items_live.py`, `bench/world.py`, `bench/crypto_world.py` |
| Runners and analysis | `bench/run_crypto.py`, `bench/run_sandbox.py`, `bench/run_live.py`, `bench/analyse_crypto.py`, `bench/analyse_sandbox.py`, `bench/sim_hierarchy.py` |
| Raw episodes and summaries | `outputs/exp2_*.jsonl`, `outputs/sandbox_*.jsonl`, `outputs/live_*.jsonl`, `outputs/*_summary.txt` |

Reproduction, on a machine with a GPU and vLLM:

```
python bench/crypto_world.py selftest
bash bench/run_crypto.sh            # Experiment 2, both models, then analysis
bash bench/run_sandbox_clean.sh     # sandbox, both models
python bench/run_live.py --model qwen2.5-32b-awq --out outputs/live_qwen2.5-32b-awq.jsonl
python bench/sim_hierarchy.py
```

Episode counts this round: Experiment 2, 3,600 per model; sandbox, 864 per model; live pages, 250 per model; total 11,160, 0 failed calls. Earlier rounds: Experiment 0, 2,520; Experiment 1, 6,480.

## Glossary: every short form, in full

| Short form | Full name or meaning |
| --- | --- |
| PRAXIS | The project's name, from the Greek word for putting theory into practice; not an acronym |
| LLM | Large language model |
| 32B, 7B | Models with 32 billion and 7 billion parameters (Qwen2.5-32B-Instruct-AWQ, Qwen2.5-7B-Instruct) |
| AWQ | Activation-aware Weight Quantization, a 4-bit compression of the 32B model so it fits one GPU |
| GPU | Graphics processing unit |
| vLLM | The open-source inference server used to run the models; a product name, not an acronym |
| SSH | Secure Shell, the remote login protocol used to reach the GPU server |
| MCP | Model Context Protocol, the tool interface through which the simulator's probes are served to the agent |
| K, A0, HINT, IN, IN_GEN, IN_CHK | Conditions: Knowledge probe (asked, no tools); plain Agent; one-sentence hint; same-domain past episode IN context; IN plus GENeric reflection; IN plus the applicability CHecK |
| XD, XU, PR6, PR5, PRX | Episode from another Domain; episode from another principle (Unrelated); six PRinciples; the same five with the matching one removed; six unrelated (X) principles |
| NOPROBE, PLAIN, SIGNAL, WARRANT | The four sandbox agents: no probes; probes without guidance; the event names its source kind; the full warrant (conditions, probes, reuse rule) |
| Warrant, MLSR | The two internal design documents: Warrant v2 (stored experience with testable conditions, a blinded judge, a tool permission matrix) and MLSR v3 (a skill as a causal graph, sparse mechanism shift, outcome-only diagnosis) |
| H3, H4 | Hypotheses 3 and 4 of those designs: roles and condition lists beat a single agent; a hierarchy prior needs fewer probes than a flat one |
| 95% interval | Bootstrap confidence interval over item families |
| PQC | Post-quantum cryptography |
| NIST, NIST IR 8547 | National Institute of Standards and Technology; its Interagency Report 8547, the post-quantum transition timeline (final 27 Oct 2026) |
| FIPS 203, 204, 205 | Federal Information Processing Standards for ML-KEM, ML-DSA and SLH-DSA (13 Aug 2024) |
| ML-KEM, ML-DSA, SLH-DSA | Module-Lattice-based Key-Encapsulation Mechanism (Kyber); Module-Lattice-based Digital Signature Algorithm (Dilithium); Stateless Hash-based Digital Signature Algorithm (SPHINCS+) |
| RFC 10024, IETF | Request for Comments 10024, the Internet Engineering Task Force standard for the hybrid key exchange X25519MLKEM768 in TLS (Aug 2026) |
| TLS, VPN, PKI | Transport Layer Security; virtual private network; public key infrastructure |
| CVE | Common Vulnerabilities and Exposures, the public identifier of a security bug (CVE-2022-3602 in OpenSSL, CVE-2024-3094 in xz) |
| LTS | Long-term support release (OpenSSL 3.5) |
| CA, CA/B Forum, SC-081 | Certificate Authority; Certification Authority Browser Forum; its ballot SC-081 shortening certificate lifetimes to 200, 100 and 47 days |
| CVP, 3SAT, NP-hard | Closest Vector Problem (a lattice problem); 3-satisfiability; a hardness class. The Aug 2026 result proves CVP hard to approximate, which supports lattice cryptography |
| Mosca, X + Y > Z | Mosca's inequality: data must stay secret X years, migration takes Y years, a large quantum computer arrives in Z years; if X + Y > Z the data is already at risk |
| HNDL | Harvest now, decrypt later |
| CBOM, SCA, SAST, DAST | Cryptography Bill of Materials; Software Composition Analysis; Static and Dynamic Application Security Testing |
| OMB M-26-15 | Office of Management and Budget memorandum M-26-15 (22 Jun 2026) on cryptographic inventories |
| ACVP | Automated Cryptographic Validation Protocol |
| X.509, JWT, SAML | Certificate format; JSON Web Token; Security Assertion Markup Language |
| ToM, FaR, POMDP | Theory of mind; Foresee and Reflect (a prompting method); partially observable Markov decision process |
| RFC (GitHub sense) | Request for Comments: a design proposal a project asks for before a large change |
| README, CONTRIBUTING, PR | A repository's front page; its contribution rules file; pull request |
| JSONL, arXiv | JSON Lines, one record per line (the raw episode files); the open preprint server, where 2512.12989 identifies a paper |
