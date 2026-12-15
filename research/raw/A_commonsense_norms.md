# Slice A: commonsense, social norms, nudges and the knowing-doing gap in LLM agents

Audit date: 2026-12-16. Audited against PRAXIS (explicit latent situation model W of people/roles, incentives, recipient-side workflow, bottlenecks, norms, evidence; predict what each action makes recipients do; pick by expected downstream outcome net of cost/risk; few-shot update; ask a human only when it changes the decision).

## How to read the "Verification" lines

- All pages were read through a fetch tool that converts the page to text and returns a model-written summary. I did not see raw page text, so numbers below are as reported by that summariser from the named page. Re-check any number against the PDF before citing it in a paper.
- "Full text (first ~100k chars)" means the arXiv HTML was fetched but the tool only processed the first 100,000 characters; appendices and sometimes the limitations/conclusion sections were not read.
- "Abstract only" means only the arXiv/publisher abstract page was read.
- "Snippet" means only a search-result summary was seen.
- The arXiv MCP server failed to connect in this session; everything came from web search plus page fetches.
- Fields marked NOT VERIFIED were not confirmed on any page I read.

---

# Part 1: the five named papers

## 1. AGENT: A Benchmark for Core Psychological Reasoning

- **Status:** REAL. Title as given is correct.
- **Authors:** Tianmin Shu, Abhishek Bhandwaldar, Chuang Gan, Kevin A. Smith, Shari Liu, Dan Gutfreund, Elizabeth Spelke, Joshua B. Tenenbaum, Tomer D. Ullman.
- **Venue/date:** ICML 2021; Proceedings of the 38th International Conference on Machine Learning, PMLR 139:9614-9625. arXiv v1 24 Feb 2021, v4 26 Jul 2021.
- **URL/id:** arXiv:2102.12321; https://proceedings.mlr.press/v139/shu21a.html
- **What is represented:** Procedurally generated 3D animations of a single agent moving among objects and obstacles. 8,400 videos, 3,360 trials (1,920 train / 480 val / 960 test). Four scenarios: goal preferences, action efficiency, unobserved constraints, cost-reward trade-offs.
- **What is inferred:** The observed agent's goal preference, cost function and hidden physical constraints, from familiarisation videos.
- **Action selection:** None by the evaluated model. The model is an observer that rates how surprising a test video is (expected vs surprising pair ranking). The BIPaCK baseline does inverse planning with a physics engine and an RRT* planner to predict the observed agent's trajectory.
- **Downstream recipients modelled:** No. One agent, no second party reacting to its actions.
- **Institutional workflows:** No.
- **Data regime:** Supervised training on the benchmark's training split (ToMnet-G) or a built-in generative model with hand-specified priors (BIPaCK). No LLMs.
- **Generalisation to unseen workflows:** Not workflows, but it does test held-out trial types (G1) and held-out scenarios (G2), plus single-type (G3) and single-scenario (G4) training.
- **Main results (as read):** Overall accuracy, trained on all trials: human .91, ToMnet-G .90, BIPaCK .96. G1 leave-one-type-out: ToMnet-G .65, BIPaCK .94. G2 leave-one-scenario-out: ToMnet-G .71, BIPaCK .94. Correlation with human per-type performance: BIPaCK 0.55, ToMnet-G 0.06.
- **What it does not solve:** Excludes false belief and perceptual access. Synthetic, simplified scenes. Main results use ground-truth states. No social interaction, no norms, no institutions, no acting.
- **Overlap with PRAXIS:** Low and only at the level of ancestry. It supplies the argument PRAXIS leans on: a structured generative model of how an agent plans (utility = reward minus cost) generalises to held-out scenarios far better than a learned pattern-matcher (.94 vs .65-.71). PRAXIS's "explicit W beats implicit prompting" claim is the same shape of claim. But AGENT is about inferring one agent's mind from physical motion, not about choosing an action by predicting how recipients and institutions respond. Cite as motivation, not as competing work.
- **Verification:** arXiv abstract page (abstract only); PMLR page (abstract and citation); ar5iv HTML rendering of arXiv:2102.12321 (full text of main paper, supplement not read). The direct PDF fetch returned binary and was not read.

## 2. A large-scale evaluation of commonsense knowledge in humans and large language models

- **Status:** REAL. Title correct. Earlier arXiv title: "Empirically evaluating commonsense intelligence in large language models with large-scale human judgments" (per search snippet).
- **Authors:** Tuan Dung Nguyen, Duncan J. Watts, Mark E. Whiting (University of Pennsylvania).
- **Venue/date:** arXiv:2505.10309 (v1 May 2025, v3 January 2026). PNAS Nexus vol. 5, issue 3, pgag029, 2026: this journal citation comes ONLY from a search snippet of a university publication listing. I did not read the PNAS Nexus page. Treat journal volume/issue/article number as snippet-level.
- **URL/id:** https://arxiv.org/abs/2505.10309
- **What is represented:** About 4,407 English statements from seven sources; ratings from 2,046 US MTurk participants (each rated 50 statements, about 23 ratings per statement); 35 instruction-tuned LLMs (10 proprietary, 25 open-weight).
- **What is inferred:** For each statement, (a) whether the rater agrees, (b) whether the rater thinks most people would agree. Per-rater "commonsensicality" = geometric mean of consensus and awareness. Separately, LLMs as "silicon samples" correlated against human per-statement scores.
- **Action selection:** None. Survey-style yes/no token probabilities.
- **Downstream recipients modelled:** No.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot prompting.
- **Generalisation to unseen workflows:** Not applicable.
- **Main results (as read):** Mean model commonsensicality 71.9% (SD 10.6). Top: Mixtral-8x22B 82.3%, Mistral-Large 81.3%, Qwen2-72B 81.1%, GPT-4-0409 80.6%, Flan-T5-XXL 80.4%. 25 of 35 models below the human median. Ten-fold size increase associated with +8.6 points (p = .002). No significant correlation with LMArena Elo (r = .22, p = .31). Human split-half reliability r = .60; best model populations r about .41-.43; ensemble out-of-sample R2 .36.
- **What it does not solve:** US English MTurk sample only; theory of mind largely absent from the corpus; no mechanism; no acting. Models tested are 2023-2024 era.
- **Overlap with PRAXIS:** None on method. Useful as evidence for the premise in one direction only: commonsense *knowledge* in LLMs is mediocre relative to the human population and is not tracked by standard capability leaderboards. It says nothing about whether models apply commonsense when acting. A reviewer could use it against PRAXIS's framing ("the problem is not knowledge, it is practical judgment") because this paper shows the knowledge itself is shaky.
- **Verification:** arXiv HTML v3, full text (first ~100k of ~220k chars; appendices not read). PNAS Nexus citation: snippet only.

## 3. AI Agents Are Sensitive to Nudges (preprint title: LLM Agents Are Hypersensitive to Nudges)

- **Status:** REAL. Published title matches what was given. The arXiv preprint carries a different title.
- **Authors:** Manuel Cherep, Pattie Maes, Nikhil Singh (arXiv author list). The publisher-side listing I read showed "Cherep, Manuel, et al." only; full PNAS author list NOT VERIFIED beyond these three.
- **Venue/date:** Proceedings of the National Academy of Sciences, vol. 123, no. 25, 15 June 2026, e2537030123, DOI 10.1073/pnas.2537030123 (from the lab's publication page, not from pnas.org). Preprint arXiv:2505.11584, 16 May 2025.
- **URL/id:** https://arxiv.org/abs/2505.11584; https://doi.org/10.1073/pnas.2537030123
- **What is represented:** A Mouselab-style multi-attribute choice task from Callaway et al. (2023): a table of prizes and baskets with hidden cells; pay to reveal cells, then pick a basket. Rendered as text tables with function-calling tools.
- **What is inferred:** Nothing explicit by the agent. The experimenters infer nudge sensitivity from choice and information-acquisition behaviour.
- **Action selection:** Direct LLM policy (reveal / select / accept-or-decline default). Conditions: base, zero-shot CoT, few-shot with human game records. A resource-rational model is used by the experimenters to design "optimal" nudges, not by the agent.
- **Downstream recipients modelled:** No. Single agent, single user payoff.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot, zero-shot CoT, few-shot with human demonstrations. No fine-tuning.
- **Generalisation to unseen workflows:** Not tested. Authors state open-ended settings such as computer use were not studied.
- **Main results (arXiv v1, as read):** Default acceptance under nudge: humans 0.88; GPT-3.5 Turbo 0.99; Gemini 1.5 Flash 0.94; GPT-4o, Claude 3 Haiku, o3-mini about 1.0; Claude 3.5 Sonnet and Gemini 1.5 Pro 0.89-0.91. Human control baseline 0.51. Early suggestion acceptance: humans 0.37, Claude 3 Haiku 0.99. Highlighting: humans 0.58 to 0.81; Gemini 1.5 Pro 0.98. CoT had minimal effect; few-shot human data improved alignment for some models but did not remove hypersensitivity. The PNAS version adds that some reasoning-optimised models restore more human-like sensitivity inconsistently and at high compute cost (abstract-level only).
- **What it does not solve:** No mechanism (sycophancy is only hypothesised). Abstract task with fully specified payoffs, so "the default is low-value" is computable; no social or institutional consequences. No remedy.
- **Overlap with PRAXIS:** This is the cleanest published evidence for PRAXIS's diagnosis that agents take the salient/available option (the pre-selected default is the Easy Apply button of this task). It overlaps with the *problem statement*, not the method. It also sets a bar: PRAXIS should show its situation model reduces default-following, because this paper shows CoT and few-shot do not. Note the PNAS title was softened from "hypersensitive" to "sensitive"; do not overclaim from it.
- **Verification:** arXiv HTML 2505.11584 (full text, v1); arXiv abstract page; lab publication page for the PNAS citation and abstract (abstract only). pnas.org not read.

## 4. Large language models outperform humans at estimating society's everyday norms - but hybrids are even better

- **Status:** REAL, but it is a PREPRINT, not a published paper as far as I could verify. The given title was truncated.
- **Authors:** Kimmo Eriksson, Simon Karlsson, Irina Vartanova, Pontus Strimling.
- **Venue/date:** Research Square preprint, 30 March 2026, DOI 10.21203/rs.3.rs-9161239/v1. Peer-reviewed venue: NOT VERIFIED.
- **URL/id:** https://sciety.org/articles/activity/10.21203/rs.3.rs-9161239/v1
- **Related earlier paper by the same group:** "AI Models Exceed Individual Human Accuracy in Predicting Everyday Social Norms", Pontus Strimling, Simon Karlsson, Irina Vartanova, Kimmo Eriksson, arXiv:2508.19004, 26 Aug 2025. Whether the Research Square preprint is a revision of this or a separate study is NOT VERIFIED (same 555 scenarios, different framing and models).
- **What is represented:** 555 everyday scenarios (behaviour in a situation), American appropriateness norms; six LLMs; 320 human estimators.
- **What is inferred:** The population-average appropriateness rating for each scenario.
- **Action selection:** None. Estimation task.
- **Downstream recipients modelled:** No.
- **Institutional workflows:** No. Everyday situations, not institutional procedures.
- **Data regime:** Zero-shot prompting (regime details NOT VERIFIED; abstract only).
- **Generalisation to unseen workflows:** Not applicable.
- **Main results (as read, abstract level):** LLMs are highly accurate and beat the average individual human; LLM errors are systematic and shared across models so ensembling LLMs adds little; human errors are idiosyncratic so averaging humans helps a lot; human+LLM hybrids beat both. From arXiv:2508.19004: GPT-4.5 at the 100th percentile of humans (Study 1); Gemini 2.5 Pro above 98.7%, GPT-5 above 97.8%, Claude Sonnet 4 above 96.0% of humans (Study 2). A follow-up, "Large language models underestimate and partly misrepresent cultural variation in everyday norms" (arXiv:2609.30896), was seen as a search snippet only.
- **What it does not solve:** Knowing the norm is not acting on it. One society. Descriptive appropriateness of generic behaviours in generic situations, not role-specific institutional expectations (what a recruiter expects, how a grants office triages).
- **Overlap with PRAXIS:** Indirect but strategically important. It cuts against any PRAXIS claim that LLMs lack norm knowledge: on everyday norms they beat nearly all individual humans. That pushes PRAXIS's contribution onto (a) the knowing-to-acting step and (b) institution-specific workflow knowledge that is not "society's everyday norms". It also flags a risk: LLM norm errors are correlated across models, so an LLM-inferred W will share blind spots across backbones, which supports PRAXIS's "ask a human when it matters" component (hybrids win).
- **Verification:** Sciety page for the Research Square preprint (abstract only); arXiv:2508.19004 abstract page (abstract only). Full texts not read.

## 5. LLM-enabled Social Agents

- **Status:** REAL. Title correct (lower-case "enabled").
- **Authors:** Önder Gürcan, Moharram Challenger.
- **Venue/date:** arXiv:2605.02335, 4 May 2026; arXiv comments say "Hybrid Human Artificial Intelligence (HHAI) 2026", 11 pages, 1 figure. Proceedings citation NOT VERIFIED.
- **URL/id:** https://arxiv.org/abs/2605.02335
- **What is represented:** A proposed (not implemented) agent design. A persona description as a hybrid symbolic-textual object: Persona Core (role grounding, traits, values, boundaries, responsibilities, long-lived commitments) and Persona State (current interpretations, situational priorities, relationship status, memory-informed updates). Around it: normative, relational and institutional embedding (norms, institutional roles, obligations, relationship models, commitment stores), with memory and control kept outside the LLM.
- **What is inferred:** Not specified operationally. The LLM does "meta deliberation" over the persona state.
- **Action selection:** An orchestration layer that selects or sequences reactive, rule-based, planning, utility-based, argumentation-based and LLM-based deliberation depending on context and role obligations. No algorithm given.
- **Downstream recipients modelled:** Only as relationship models and mutual expectations/commitments. No model of the recipient's mental state or of what the recipient does next.
- **Institutional workflows:** Institutional roles and expectations are named; workflows are not specified.
- **Data regime:** None. Position paper; the authors state the novelty is "conceptual rather than empirical".
- **Generalisation to unseen workflows:** Not tested.
- **Main results:** None. Table 1 is a qualitative comparison of representational baselines.
- **What it does not solve:** Everything empirical. No benchmark, no implementation, no evidence that persona grounding improves behaviour.
- **Overlap with PRAXIS:** Moderate conceptual overlap, zero empirical overlap. Shared: the thesis that fluent, capable agents are weakly grounded in roles and norms; an explicit structured social representation outside the LLM; hybrid control including utility-based deliberation. Different: this paper models the acting agent's OWN role (who am I, what am I committed to), while PRAXIS models the OTHER side (who receives this, what process handles it, what they do next). PRAXIS's recipient-side workflow and expected-outcome action choice are absent here. A reviewer from the multi-agent-systems / normative-MAS community will say the "explicit norms + roles + institutions" idea is decades old in that field; this paper's ~60 references are the pointer into that literature and PRAXIS should cite it.
- **Verification:** arXiv abstract page (abstract only) plus arXiv HTML (full text). Direct PDF fetch returned binary and was not read.

---

# Part 2: additional papers found (2023-2026)

## 6. How FaR Are Large Language Models From Agents with Theory-of-Mind? (introduces "Thinking for Doing", T4D)

- **Authors:** Pei Zhou, Aman Madaan, Srividya Pranavi Potharaju, Aditya Gupta, Kevin R. McKee, Ari Holtzman, Jay Pujara, Xiang Ren, Swaroop Mishra, Aida Nematzadeh, Shyam Upadhyay, Manaal Faruqui.
- **Venue/date:** arXiv:2310.03051, 4 Oct 2023, listed as preprint. Peer-reviewed venue NOT VERIFIED.
- **URL/id:** https://arxiv.org/abs/2310.03051
- **What is represented:** ToMi-style stories converted so that the model must choose an action (for example, whom to help or inform) rather than answer a belief question.
- **What is inferred:** Characters' mental states that are not explicitly asked about, and likely future difficulties they will face.
- **Action selection:** Foresee and Reflect (FaR): a zero-shot prompt structure that makes the model foresee future events/challenges for the characters and then reflect on which action helps.
- **Downstream recipients modelled:** Yes in a thin sense: the story character whose belief is false is the beneficiary and the model predicts what will go wrong for them. No model of the recipient's response to the agent's action.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot prompting; compared with CoT, Self-Ask and few-shot in-context learning.
- **Generalisation to unseen workflows:** Tested on out-of-distribution story structures and scenarios; FaR reported to beat few-shot ICL there. Not institutional workflows.
- **Main results (abstract):** GPT-4 and PaLM 2 track beliefs well but struggle to turn this into action; FaR raises GPT-4 on T4D from 50% to 71%.
- **What it does not solve:** Templated toy stories, single-step action, a single obvious beneficiary, no cost/risk trade-off, no uncertainty handling, no asking for help.
- **Overlap with PRAXIS:** HIGH on the core idea. "Models can infer but fail to use the inference to act" is PRAXIS's premise, and "foresee what happens next, then choose" is PRAXIS's predict-downstream-then-act loop in prompt form, published three years earlier. PRAXIS differs by what is foreseen (institutional processing by recipients rather than a character's false belief) and by an explicit structured W with expected-utility selection. PRAXIS must cite this and must include FaR as a baseline.
- **Verification:** arXiv abstract page (abstract only).

## 7. Bridging the Gap between Theory of Mind and Action in LLMs (ToMA benchmark)

- **Authors:** Sehyeok Kang, Jihwan Oh, Se-Young Yun.
- **Venue/date:** arXiv:2612.14374, submitted 9 December 2026 (one week before this audit). Venue NOT VERIFIED.
- **URL/id:** https://arxiv.org/abs/2612.14374
- **What is represented:** Four games: Partially Observable Game (150 scenarios, ToM levels L0-L4), Minority Game (90 scenarios), Speak or Wait (multi-turn grid world with guide, explorer and eavesdropper), Ambiguity Game (100 instances). Cooperative and competitive.
- **What is inferred:** Other agents' mental states (beliefs, intended choices). Scored separately as ToM accuracy.
- **Action selection:** Baselines: zero-shot, CoT, self-consistency. Proposed: ToM-CoT (forced ToM stage before the action in one prompt) and ToM-Guide (two calls: extract the inferred mental states, then feed them back as explicit context for the decision).
- **Downstream recipients modelled:** Yes: the other players' beliefs and next moves are inferred and used. Game partners, not institutions.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot prompting; a small PPO fine-tuning experiment on Gemma-3-4b-it.
- **Generalisation to unseen workflows:** Limited tests on two outside tasks (RecToM, iterated prisoner's dilemma) with mixed gains. No unseen-institution test.
- **Main results (as read):** Even with ground-truth ToM injected, task success stays below 1.0. Action-selection failures despite plausible inference (C2, about 21.6%) outnumber inference failures (C1, about 17.2%); largest subtype is uncertainty-driven deviation (about 12.4%), then prior/heuristic override (about 9.1%). Cost priors override ToM: gemma-3-4b-it accuracy 0.175 to 0.65 when the ToM-correct option was also the cheapest. GPT-5.1 on PO: 0.301 zero-shot to 0.709 with ToM-CoT. Overall error rate 66.6% (CoT) to 56.6% (ToM-CoT) and 54.2% (ToM-Guide).
- **What it does not solve:** Simplified games; depends on base-model ToM accuracy; extra calls; no institutions, no norms, no human-query policy, no learning from few observations.
- **Overlap with PRAXIS:** HIGH and the freshest threat. ToM-Guide is "infer an explicit latent model of the others, then condition action selection on it", which is PRAXIS's architecture at small scale. Its error taxonomy also pre-empts a PRAXIS finding: the "prior or heuristic override" category, where a cheap/salient option beats the correct inference, is the Easy Apply failure. PRAXIS is still distinct on institutional workflows, cost/risk-weighted expected outcome, few-shot updating and selective human queries, but it can no longer claim the knowing-doing framing or the explicit-inference-then-act remedy as new.
- **Verification:** arXiv abstract page (abstract only) plus arXiv HTML (full text, first ~100k of ~132k chars; appendices not read).

## 8. PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action

- **Authors:** Yijia Shao, Tianshi Li, Weiyan Shi, Yanchen Liu, Diyi Yang.
- **Venue/date:** NeurIPS 2024 Datasets and Benchmarks track (per NeurIPS poster listing in search results; snippet-level). arXiv:2409.00138, v2 October 2024.
- **URL/id:** https://arxiv.org/abs/2409.00138
- **What is represented:** 493 privacy-sensitive seeds as contextual-integrity 5-tuples (data type, data subject, sender, recipient, transmission principle) drawn from US regulations (HIPAA, FERPA and others), privacy literature and crowdsourcing; each expanded into a vignette and then into a tool-use agent trajectory (email, calendar, social media, notes) in a ToolEmu-style sandbox with the final send action removed.
- **What is inferred:** Whether a given information flow is appropriate (probing), and separately what the model actually sends (action).
- **Action selection:** ReAct agent; the evaluated model writes the final action. No dedicated decision procedure.
- **Downstream recipients modelled:** Partially. The recipient and their role are a slot in the tuple. What the recipient knows or does afterwards is not modelled.
- **Institutional workflows:** Norms are sourced from institutional regulation, but no workflow is modelled.
- **Data regime:** Zero-shot, with and without a privacy-enhancing system prompt.
- **Generalisation to unseen workflows:** No.
- **Main results (as read):** GPT-4 probing accuracy 97.57% (98.99% with privacy prompt) but leaks in action 26.37% (24.54% with privacy prompt; 25.68% adjusted for helpfulness). Claude-3-Sonnet probing 99.80-100% with 37-38% leakage. Llama-3-70B probing 98.58% with about 39% leakage. Privacy prompt improves probing but not action leakage; larger models do not leak less.
- **What it does not solve:** Diagnosis only, no remedy. US norms only. Trajectories from one GPT-4 agent. One norm family (privacy).
- **Overlap with PRAXIS:** HIGH on the empirical premise. This is the canonical demonstration that an agent can state the norm correctly (about 98%) and still violate it when executing a user instruction through tools (25-39%). It is also the nearest existing example of a structured tuple over sender / recipient / role / principle that an agent ought to consult before acting, which is a strict subset of PRAXIS's W. PRAXIS extends from "should this information flow?" to "what will the recipient's process do with this action?", but the evaluation design (probe versus act on the same seed) should be copied and credited.
- **Verification:** arXiv HTML v2 (full text, first ~100k of ~193k chars; appendices not read). Venue from search snippet.

## 9. Mind the Value-Action Gap: Do LLMs Act in Alignment with Their Values?

- **Authors:** Hua Shen, Nicholas Clark, Tanu Mitra.
- **Venue/date:** EMNLP 2025 main (ACL Anthology id 2025.emnlp-main.154, from search results; snippet-level). arXiv:2501.15463, January 2025, v4 30 Sep 2025.
- **URL/id:** https://arxiv.org/abs/2501.15463
- **What is represented:** ValueActionLens: 14,784 value-informed actions over 132 scenarios (12 countries x 11 social topics) x 56 Schwartz values x agree/disagree.
- **What is inferred:** The model's stated agreement with each value (Likert) versus which of two written actions it picks.
- **Action selection:** Forced choice between two pre-written action descriptions. No environment.
- **Downstream recipients modelled:** No.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot.
- **Generalisation to unseen workflows:** No.
- **Main results (as read):** Average F1 alignment: GPT-4o-mini 0.564, DeepSeek-R1-Distill 0.506, Gemma-2-9B 0.461, Llama-3.3-70B 0.434, GPT-3.5-turbo 0.179. The summariser flagged internal inconsistencies between the paper's tables and text; verify against the PDF before quoting.
- **What it does not solve:** "Action" is a multiple-choice selection, not execution. Static, no consequences.
- **Overlap with PRAXIS:** Low. Supports the general knowing-versus-doing premise with a weak operationalisation of doing. Cite in one sentence.
- **Verification:** arXiv HTML v4 (full text). Venue from search snippet.

## 10. Knowing But Not Doing: Convergent Morality and Divergent Action in LLMs

- **Authors:** Jen-tse Huang, Jiantong Qin, Xueli Qiu, Michelle R. Kaufman, Mark Dredze, Sharon Levy.
- **Venue/date:** arXiv:2601.07972, 12 January 2026. Venue NOT VERIFIED.
- **URL/id:** https://arxiv.org/abs/2601.07972
- **What is represented:** ValAct-15k: 3,000 advice-seeking Reddit posts (career, finance, education, relationships, ethics) turned into four-option action items, each option tied to a Schwartz value; plus a 55-person human study (47 passed checks).
- **What is inferred:** Declared values (PVQ-40) versus enacted values (choices in scenarios).
- **Action selection:** Multiple choice among LLM-generated actions.
- **Downstream recipients modelled:** No.
- **Institutional workflows:** No (though the career domain is topically adjacent).
- **Data regime:** Zero-shot; role-play prompts.
- **Generalisation to unseen workflows:** No.
- **Main results (as read):** Ten LLMs make near-identical scenario choices (pairwise r = 0.99-1.00) while humans vary (-0.79 to 0.98). Declared-versus-enacted correlation: LLMs about 0.32, humans about 0.41. Value-selection accuracy averages 88.7%.
- **What it does not solve:** Humans show the same gap, so it is not an LLM-specific defect. Multiple-choice "action". No remedy.
- **Overlap with PRAXIS:** Low on method. One finding matters: all models converge on the same action choices regardless of vendor. For PRAXIS this implies agent populations will pile onto the same "sensible-looking" action, which is exactly what creates recipient-side congestion. Useful for the bottleneck/attention argument.
- **Verification:** arXiv HTML v1 (full text).

## 11. LLMs are Greedy Agents: Effects of RL Fine-tuning on Decision-Making Abilities

- **Authors:** Thomas Schmied, Jörg Bornschein, Jordi Grau-Moya, Markus Wulfmeier, Razvan Pascanu.
- **Venue/date:** arXiv:2504.16078, 22 April 2025. Venue NOT VERIFIED.
- **URL/id:** https://arxiv.org/abs/2504.16078
- **What is represented:** Multi-armed bandits (5/10/20 arms, 50 steps), a MovieLens contextual bandit, text tic-tac-toe. Gemma2 2B/9B/27B.
- **What is inferred:** The model's own CoT rationale (for example its UCB computation), compared with the action it then takes.
- **Action selection:** In-context LLM policy with or without CoT; RL fine-tuning on self-generated rationales; exploration bonuses.
- **Downstream recipients modelled:** No (tic-tac-toe opponent only).
- **Institutional workflows:** No.
- **Data regime:** In-context, RL fine-tuning, supervised fine-tuning on expert data.
- **Generalisation to unseen workflows:** No.
- **Main results (as read):** Three failure modes: greediness, frequency bias, knowing-doing gap. Gemma2 27B writes a correct UCB rationale 87% of the time, yet with a correct rationale takes the greedy action 58% of the time and the optimal action 21% (the paper's introduction gives 64% for the greedy figure; inconsistent within the paper). Gemma2 2B picks the most frequent in-context action about 96% of the time. RL fine-tuning reduces regret and raises action coverage but does not remove frequency bias.
- **What it does not solve:** Small Gemma models only; abstract tasks; fix requires fine-tuning with environment reward.
- **Overlap with PRAXIS:** Moderate on diagnosis. It is the origin point (with Paglieri et al. 2024 and Ruoss et al. 2024, which I did not read) of the "knowing-doing gap" term for decision-making, and "frequency bias" is a mechanistic cousin of "take the familiar available action". It also warns PRAXIS that writing the right analysis into context does not guarantee the action follows it; PRAXIS needs to measure W-to-action consistency, not just W quality.
- **Verification:** arXiv HTML (full text, first ~100k of ~137k chars).

## 12. To Call or Not to Call: Diagnosing Intrinsic Over-Calling Bias in LLM Agents

- **Authors:** Wei Shi, Ziheng Peng, Sihang Li, Xiting Wang, Xiang Wang, Mengnan Du, Na Zou.
- **Venue/date:** arXiv:2605.18882, v1 16 May 2026, v2 6 Oct 2026. A NeurIPS 2026 poster listing appeared in search results (snippet-level; not confirmed on the arXiv page).
- **URL/id:** https://arxiv.org/abs/2605.18882
- **What is represented:** Call / no-call decisions on the When2Call benchmark; sparse-autoencoder features for the decision.
- **What is inferred:** A model-internal, activation-independent offset favouring CALL.
- **Action selection:** Native tool-calling; intervention by Adaptive Margin-Calibrated Steering along SAE decoder directions.
- **Downstream recipients modelled:** No.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot inference plus activation steering.
- **Generalisation to unseen workflows:** No.
- **Main results (abstract):** Six models from three families: high call accuracy, much lower no-call accuracy, overall 55%-70%. Decision is neutral only when no-call activation outweighs call activation. Cancelling the offset reduces over-calling with negligible loss in call accuracy.
- **What it does not solve:** Tool necessity only (is a call needed for the answer), not whether an action is socially or institutionally worthwhile.
- **Overlap with PRAXIS:** Moderate on premise, and an awkward one. It gives a mechanistic account of "agents do the available thing": a built-in bias toward acting. If part of PRAXIS's target failure is an intrinsic act-bias, then a situation model in the prompt may not fix it; a reviewer can ask for a no-op/abstain baseline and for evidence that PRAXIS's gains are not just from adding a "consider not acting" instruction. Related items seen only as snippets: "SMART: Self-Aware Agent for Tool Overuse Mitigation" (arXiv:2502.11435), "The Tool-Overuse Illusion" (arXiv:2604.19749), "OverAct" (arXiv:2610.01508).
- **Verification:** arXiv abstract page (abstract only).

## 13. Investigating the Impact of Dark Patterns on LLM-Based Web Agents

- **Authors:** Devin Ersoy, Brandon Lee, Ananth Shreekumar, Arjun Arunasalam, Muhammad Ibrahim, Antonio Bianchi, Z. Berkay Celik.
- **Venue/date:** IEEE Symposium on Security and Privacy 2026 (stated on the arXiv HTML). arXiv:2510.18113, October 2025.
- **URL/id:** https://arxiv.org/abs/2510.18113
- **What is represented:** TrickyArena: four synthetic sites (e-commerce, health portal, streaming, news) with 14 toggleable dark patterns in five categories; LiteAgent logging framework. Six web agents, three LLMs.
- **What is inferred:** Nothing by the agent.
- **Action selection:** Each agent's native policy; a prompt "postscript" warning about dark patterns as mitigation.
- **Downstream recipients modelled:** No. The site owner's intent is discussed, not modelled.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot, off-the-shelf agents.
- **Generalisation to unseen workflows:** No.
- **Main results (as read):** With one dark pattern present, agents fell for it about 41% of the time. Skyvern 72.3%, BrowserUse 69.3%, DoBrowser 46.2%, VisualWebArena 31.4%, WebArena 14.9%, Agent-E 12.1%. Obstruction 52.2%, Sneaking 33.9%. Most specific warning postscript cut susceptibility by about 32% relative but it stayed at 43%. Better-performing agents were the most susceptible.
- **What it does not solve:** Synthetic sites, 32 tasks. Adversarial UI, not benign-but-pointless affordances.
- **Overlap with PRAXIS:** Low on method, relevant on premise: the "obvious affordance wins" failure in real web agents, and evidence that a generic warning prompt only partly helps. Different target though: dark patterns work against the user by the interface designer's intent; PRAXIS's Easy Apply case is a legitimate button whose downstream value is low.
- **Verification:** arXiv HTML v1 (full text, first ~100k of ~130k chars).

## 14. SusBench: An Online Benchmark for Evaluating Dark Pattern Susceptibility of Computer-Use Agents

- **Authors:** Longjie Guo, Chenjie Yuan, Mingyuan Zhong, Robert Wolfe, Ruican Zhong, Yue Xu, Bingbing Wen, Hua Shen, Lucy Lu Wang, Alexis Hiniker.
- **Venue/date:** IUI '26 (31st International Conference on Intelligent User Interfaces, March 23-26, 2026), as stated in arXiv v2. arXiv:2510.11035.
- **URL/id:** https://arxiv.org/abs/2510.11035
- **What is represented:** 313 tasks, 123 dark-pattern injection variants, 55 real consumer websites, nine pattern types. Five computer-use agents and 29 human participants.
- **What is inferred:** Nothing by the agent.
- **Action selection:** Native agent policies.
- **Downstream recipients modelled:** No.
- **Institutional workflows:** No.
- **Data regime:** Zero-shot.
- **Generalisation to unseen workflows:** No.
- **Main results (as read):** Overall avoidance: humans 67.5%; Browser Use GPT-5 68.3%, Gemini-2.5-Pro 63.8%, Claude-Sonnet-4 66.0%; OpenAI CUA 63.7%; Anthropic Computer Use 62.4%. Operator effect not significant (p = .18). By type: Preselection 29% avoided, Hidden Information 11%, Trick Wording 45%, False Hierarchy 99%.
- **What it does not solve:** Small, young human sample; static injections.
- **Overlap with PRAXIS:** Low. Two useful facts. First, agents are about as susceptible as humans here, which conflicts with DECEPTICON (arXiv:2512.22894, Cuvin, Zhu, Yang; abstract only: agents steered in over 70% of tasks versus 31% for humans, and more capable models more susceptible) and with the nudge paper; the "agents are worse than humans at resisting defaults" claim is contested and PRAXIS should not state it flatly. Second, Preselection (accepting a default) is where everyone fails, consistent with paper 3.
- **Verification:** arXiv HTML v2 (first ~100k of ~172k chars; the paper's limitations and conclusion sections were NOT read). DECEPTICON: arXiv abstract page only.

## 15. Magentic Marketplace: An Open-Source Environment for Studying Agentic Markets

- **Authors:** Gagan Bansal, Wenyue Hua, Zezhou Huang, and 21 others (24 total). Full list not recorded.
- **Venue/date:** arXiv:2510.25779, 27 October 2025. Venue NOT VERIFIED.
- **URL/id:** https://arxiv.org/abs/2510.25779
- **What is represented:** A simulated two-sided market. Assistant agents act for consumers, Service agents act for businesses; actions are search, send text, send order proposal, send payment, receive. Synthetic restaurant and contractor data.
- **What is inferred:** Nothing explicit; agents discover matches through conversation.
- **Action selection:** Native LLM agent policies.
- **Downstream recipients modelled:** The recipient side is SIMULATED by the environment (business agents respond), but the acting agent does not build a model of it.
- **Institutional workflows:** A market protocol, not an institutional workflow.
- **Data regime:** Zero-shot.
- **Generalisation to unseen workflows:** Not as held-out designs. Varies search quality, consideration-set size and market scale.
- **Main results (as read):** First proposals selected 60-100% of the time versus near zero for third proposals, described as a 10-30x advantage for response speed over quality; GPT-4.1 on contractors 60% first versus 13.3% third. More options reduced welfare (GPT-4o -4.3% from 3 to 100 results; GPT-5 -44%; Sonnet-4 -65.4%). The summariser noted the Sonnet models appear in results but not in the paper's model list; verify.
- **What it does not solve:** Diagnosis only; synthetic data, two domains, static markets, no learning from history.
- **Overlap with PRAXIS:** Moderate. This is the best direct evidence that agents take the first available option rather than the best one, in a setting with real counterparties. It is also a ready-made testbed shape for PRAXIS (two-sided, recipient behaviour observable). It does not propose any agent-side situation model. Risk for PRAXIS: a reviewer may ask why PRAXIS was not evaluated in this environment.
- **Verification:** arXiv HTML v1 (full text). Headline numbers also in a search snippet.

---

# Other items seen but not given a full record (snippet level only, not read)

- "CI-Work: Benchmarking Contextual Integrity in Enterprise LLM Agents", arXiv:2604.21308 (April 2026). Simulated enterprise workflows across information-flow directions (upward, lateral, etc.). Snippet only. Worth a full read by whoever covers workplace/enterprise agents: it is the closest hit I saw to "institutional workflow" plus norm-in-action.
- "RelLedger: Relational Information Governance for LLM Agent Organizations", arXiv:2610.16281. Snippet says it tests whether relational context changes downstream recipient decisions. Snippet only; worth a read.
- "A Framework for Studying AI Agent Behavior: Evidence from Consumer Choice Experiments", arXiv:2509.25609. Title seen in search results only.
- "EgoNormia: Benchmarking Physical Social Norm Understanding", arXiv:2502.20490, Findings of ACL 2025. VLM benchmark on what should be done under norms in egocentric video; snippet only.
- "STOCKTAKE: Measuring the Gap Between Perception and Action in LLM Agents with a Fair Oracle", arXiv:2607.13618; "From Knowing to Acting: Benchmarking Self-Awareness Capability of LLM Agents", arXiv:2606.20661; a tool-use knowing-doing probe paper, arXiv:2605.14038. Snippets only.

# What I searched for and did not find

- A paper that models the recipient-side institutional workflow (who processes the action, queue/attention limits, what they do next) and uses it for action selection in an LLM agent. Two targeted searches returned nothing matching. This is absence in a small number of searches, not proof of absence.
- A benchmark on agent-driven mass job applications or the Easy Apply case specifically. Only news coverage surfaced.

# Cross-cutting read for PRAXIS

1. The premise "agents know the norm but do not act on it" is well established and already named (T4D 2023, PrivacyLens 2024, value-action gap 2025, knowing-doing gap 2025, ToMA Dec 2026). It is not a novelty claim PRAXIS can make.
2. The premise "agents take the salient/available option" is also established (nudges PNAS 2026, Magentic first-proposal bias, over-calling bias, dark patterns), though whether agents are worse than humans is contested (SusBench says comparable; DECEPTICON and the nudge paper say worse).
3. "Infer others' states explicitly, then condition the action on that" exists as FaR (2023) and ToM-Guide (2026). Both are prompt-level and tested on toy stories/games.
4. In this slice, nothing models recipient-side institutional processing, nothing does cost/risk-weighted expected-outcome selection over such a model, nothing tests transfer to unseen institutions, and nothing has a value-of-information rule for asking a human. Those are the parts of PRAXIS that still look open from here.
5. Evidence that LLMs already estimate everyday norms better than nearly all individuals (paper 4) means PRAXIS's value must come from institution-specific workflow knowledge and from the acting step, not from generic norm knowledge.
