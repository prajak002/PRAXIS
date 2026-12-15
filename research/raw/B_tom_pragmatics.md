# B. Prior-art threat: theory of mind, inverse planning, pragmatics, and their LLM descendants

Audit date: 2026-12-16. Slice: cognitive-science models of other minds and the LLM work that uses them to choose the agent's own action.

Conventions
- "NOT VERIFIED" means I did not read a page that confirms the field. Nothing is filled in from memory without that label.
- Numbers are only those returned from pages I fetched. Pages were read through a fetch tool that summarises the page, so numbers come from that summary of the page text, not from my own reading of tables or figures. Treat any number you intend to cite as needing one direct check against the PDF.
- Long arXiv HTML pages were read only up to the first 100,000 characters (noted per item). Appendices were therefore mostly unread.
- "Recipients modelled" = does the agent model the people who receive ITS OWN action and what they do next. "Institutional workflow" = a multi-step organisational process (stages, queues, hand-offs, attention limits), as opposed to one or several individual minds.

---

## 0. Blunt summary

PRAXIS's decision rule (infer a latent model of the other parties, predict their response to each of my candidate actions, pick the action with best expected downstream outcome, update the model from observations) is not new. It is the interactive POMDP (item 6) stated informally, with Bayesian theory of mind (items 1-3) as the inference half. LLM instantiations of that same loop already exist: Social World Models (item 17), ToMA (item 18), Explore-Generate-Simulate (item 20), Hypothetical Minds (item 14), CLIPS (item 9), AutoToM with a helping planner (item 13). "Ask a human only when the answer would change the decision" is value of information, published for LLM agents in 2025-2026 (item 24).

What none of the 24 items here represents: the recipient as an institution with a process. Every item models one or a few individual minds (beliefs, goals, intentions, preferences, strategies). None has stages, queues, screening filters, hand-offs between roles, or a finite attention budget on the receiving side. Sotopia-ToM (item 21) has organisational roles and sharing policies but, per the page I read, no sequential process. That is the only place PRAXIS is not already covered by this slice. It is covered or not covered by other literatures (process mining, organisational science, queueing, market design) that are outside this slice and that I did not search.

---

## 1. Action understanding as inverse planning

- Authors: Chris L. Baker, Rebecca Saxe, Joshua B. Tenenbaum
- Venue/date: Cognition 113(3), 329-349, 2009. DOI 10.1016/j.cognition.2009.07.005
- URL: https://dspace.mit.edu/handle/1721.1/60852
- Represented: an intuitive theory of an intentional agent as an approximately rational planner (goals, beliefs about the world, a planning model).
- Inferred: the agent's goal, as a Bayesian posterior obtained by inverting the planning model (likelihood of observed actions under each goal times a goal prior).
- Action selection: none. The model is an observer. It does not choose actions of its own.
- Recipients of own action modelled: no.
- Institutional workflow: no. One agent in a maze.
- Data regime: three psychophysical experiments with animated agents in simple mazes; model fit to human judgements. No learning from data in the ML sense.
- Generalisation to unseen situations: not tested as such; different goal priors compared.
- Main results: abstract reports support for approximately rational inference in human goal attribution. No numbers read.
- Does not solve: acting; multi-agent response prediction; anything beyond spatial goals.
- Overlap with PRAXIS: this is the inference half of PRAXIS ("infer latent incentives from behaviour by assuming rational planning"). PRAXIS's W inference over "people/roles and their incentives" is inverse planning with a richer hypothesis space. Not new as an idea.
- Verification: read the MIT DSpace record page (bibliographic details and abstract, summarised by the fetch tool). Full text not read.

## 2. Rational quantitative attribution of beliefs, desires and percepts in human mentalizing

- Authors: Chris L. Baker, Julian Jara-Ettinger, Rebecca Saxe, Joshua B. Tenenbaum
- Venue/date: Nature Human Behaviour 1(4), article 0064, published online 13 March 2017. DOI 10.1038/s41562-017-0064
- URL: https://www.nature.com/articles/s41562-017-0064 (redirects to a login page; not readable)
- Represented: NOT VERIFIED from the paper. The title states beliefs, desires and percepts.
- Inferred: NOT VERIFIED from the paper.
- Action selection: NOT VERIFIED; to my knowledge this is again an observer model, but I did not read a page that says so.
- Recipients modelled / institutional workflow: NOT VERIFIED (nothing in the metadata suggests either).
- Data regime, generalisation, results: NOT VERIFIED.
- Overlap with PRAXIS: by title, joint inference over beliefs and desires under partial observability, which is the "evidence + uncertainty" component of W applied to one mind. Assessment of depth of overlap is NOT VERIFIED.
- Verification: Crossref API record only (title, authors, journal, volume, issue, article number, date). No abstract was in the record. Nature page and a PubMed search both failed. Content fields are unverified.

## 3. The naive utility calculus: computational principles underlying commonsense psychology

- Authors: Julian Jara-Ettinger, Hyowon Gweon, Laura E. Schulz, Joshua B. Tenenbaum
- Venue/date: Trends in Cognitive Sciences 20(8), 589-604, August 2016. DOI 10.1016/j.tics.2016.05.011 (bibliographic details from a search result summary, not from the publisher page)
- URL: https://dspace.mit.edu/handle/1721.1/113204 ; https://cscl.yale.edu/docs/Jara-EttingerGweonShulzTenenbaum_TiCS.pdf (listed in search results, not opened)
- Represented: other people as utility maximisers who choose goals and actions by trading expected rewards against costs.
- Inferred: costs and rewards behind observed choices (per the search summary of the abstract).
- Action selection: none for the observer; it is a theory of how people reason about others.
- Recipients modelled: no. Institutional workflow: no.
- Data regime: review of developmental studies. Generalisation: not applicable.
- Main results: none read.
- Does not solve: acting on the inference; institutions.
- Overlap with PRAXIS: PRAXIS's "incentives" and "outcome net of cost and risk" are the cost/reward decomposition here, applied to recipients and then to the agent's own choice. The framing "people act where reward exceeds cost, so predict what a recruiter will bother to do" is naive utility calculus applied to a recipient.
- Verification: search-result summary only (title, authors, journal, core claim). Abstract page not fetched directly. Note the MIT record reportedly lists a different author order; the journal order above is from the search summary.

## 4. Rational Speech Acts: (a) Predicting pragmatic reasoning in language games; (b) Pragmatic language interpretation as probabilistic inference

- Authors: (a) Michael C. Frank, Noah D. Goodman. (b) Noah D. Goodman, Michael C. Frank.
- Venue/date: (a) Science 336(6084), 998, 25 May 2012, DOI 10.1126/science.1218633. (b) Trends in Cognitive Sciences 20(11), 818-829, November 2016, DOI 10.1016/j.tics.2016.08.005.
- URL: (a) https://web.stanford.edu/~ngoodman/papers/FrankGoodman-Science2012.pdf (listed, not opened). (b) https://psych205.stanford.edu/papers/GoodmanFrank17TiCS.pdf (listed, not opened).
- Represented: a speaker who chooses utterances to be informative to a listener, and a listener who inverts that speaker model with Bayes' rule; recursion between the two.
- Inferred: the intended referent / meaning.
- Action selection: the speaker's utterance is chosen by its expected effect on a modelled listener. This is "choose my action by simulating the recipient's inference".
- Recipients modelled: yes, one listener.
- Institutional workflow: no.
- Data regime: (a) reference games with human participants; the search summary says the model fits human judgements closely without free parameters. (b) review.
- Generalisation: not tested in the PRAXIS sense.
- Main results: no numbers read.
- Does not solve: non-linguistic actions, costs beyond utterance cost, multi-step recipient processes, more than one recipient.
- Overlap with PRAXIS: the speaker model is the smallest complete instance of PRAXIS's core loop (model recipient, predict recipient's reaction to each candidate action, choose). PRAXIS generalises the "listener" to an institution and the "utterance" to any action. The recursion idea is not what is new.
- Verification: (a) search-result summary of the abstract and metadata; PDF not opened. (b) Crossref API record for metadata; content from a search summary. Neither full text read.

## 5. Pragmatic and pedagogical ACTION: (a) Legibility and predictability of robot motion; (b) Showing versus doing: teaching by demonstration

- Authors: (a) Anca D. Dragan, Kenton C.T. Lee, Siddhartha S. Srinivasa. (b) Mark K. Ho, Michael Littman, James MacGlashan, Fiery Cushman, Joseph L. Austerweil.
- Venue/date: (a) ACM/IEEE HRI 2013, pp. 301-308. (b) Advances in Neural Information Processing Systems 29 (NIPS 2016); page range NOT VERIFIED (two sources disagree: 3027-3035 vs 3035-3043).
- URL: (a) https://www.ri.cmu.edu/publications/legibility-and-predictability-of-robot-motion ; (b) https://papers.nips.cc/paper/6413-showing-versus-doing-teaching-by-demonstration
- Represented: (a) an observer who infers the robot's goal from its trajectory, and the reverse inference from goal to expected trajectory. (b) a learner doing inverse RL on the demonstrator's behaviour.
- Inferred: by the modelled observer: the actor's goal / reward function.
- Action selection: the actor picks the physical action that makes the observer's inference come out right, even when that action is less efficient for the task itself.
- Recipients modelled: yes, one observer.
- Institutional workflow: no.
- Data regime: (a) human-subject experiments supporting that legibility and predictability can conflict. (b) two human experiments; standard IRL algorithms learn better from intentionally pedagogical demonstrations.
- Generalisation: not tested in the PRAXIS sense.
- Main results: no numbers read.
- Does not solve: observers with their own agenda and limited attention; multi-stage processing of the signal; social cost and norms.
- Overlap with PRAXIS: establishes, a decade ago, that RSA-style recipient modelling extends from speech to non-verbal action and that the best action for the recipient differs from the action that is "available and efficient". PRAXIS's headline claim (executable is not the same as sensible given who receives it) is this claim moved to institutional settings.
- Verification: (a) search-result summary of the CMU publication page; the direct fetch returned a redirect I did not follow. (b) NeurIPS proceedings abstract page fetched and summarised. Neither full text read.

## 6. A framework for sequential planning in multi-agent settings (interactive POMDP)

- Authors: Piotr J. Gmytrasiewicz, Prashant Doshi
- Venue/date: Journal of Artificial Intelligence Research 24, 49-79, July 2005. DOI 10.1613/jair.1579. Also arXiv:1109.2135.
- URL: https://jair.org/index.php/jair/article/view/10414
- Represented: an interactive state = physical state plus models of the other agents; those models may contain the other agents' beliefs, nested to arbitrary depth (related to types in games of incomplete information).
- Inferred: a belief over physical states and over models of others, updated by Bayes' rule from observations.
- Action selection: optimal policy maps belief states to actions, i.e. maximise expected utility while predicting how the modelled others act.
- Recipients modelled: yes, by construction; other agents' responses are part of the transition model.
- Institutional workflow: not represented as such. Nothing prevents encoding an organisation as part of the state and other-agent models, but the paper (per abstract) illustrates on "a simple application domain".
- Data regime: none; a formal framework with hand-specified models.
- Generalisation: not applicable.
- Main results: theoretical. Value iteration convergence and piecewise linear convex value functions carry over from POMDPs; exact solutions only asymptotically computable; approximations computable.
- Does not solve: where the models of others come from; scaling; open-ended natural-language situations; learning from few observations in a new setting.
- Overlap with PRAXIS: near total at the level of formalism. W is an interactive state; "predict what each action causes recipients to do next, pick best expected outcome net of cost and risk, update from observations" is I-POMDP belief update plus expected-utility action selection. A reviewer from the multi-agent planning community will say PRAXIS is an LLM-approximated I-POMDP. The honest reply is that PRAXIS contributes (i) where the model comes from (LLM prior over institutional processes) and (ii) a specific model class (workflow, not mind), not the decision rule.
- Verification: JAIR article page fetched (abstract summarised); search result confirmed pages 49-79 and the arXiv mirror. Full text not read.

## 7. A cognitive hierarchy model of games

- Authors: Colin F. Camerer, Teck-Hua Ho, Juin-Kuan Chong
- Venue/date: Quarterly Journal of Economics 119(3), 861-898, 2004.
- URL: https://econpapers.repec.org/RePEc:oup:qjecon:v:119:y:2004:i:3:p:861-898.
- Represented: a population of players at different depths of reasoning; step-0 randomises, step-k best-responds to a (Poisson) mixture of lower steps.
- Inferred: one parameter, the average number of thinking steps, fitted to experimental data.
- Action selection: best response to the predicted distribution of others' actions.
- Recipients modelled: yes, as a distribution over reasoning depths.
- Institutional workflow: no. Simultaneous-move games.
- Data regime: fitted to laboratory game data.
- Generalisation: the search summary says an average of 1.5 steps fits many games, and that values between 1 and 2 explain results from nearly 100 games (second figure is from a summary of the full text, not the abstract).
- Does not solve: sequential organisational processes; non-strategic recipients who are simply busy or rule-bound.
- Overlap with PRAXIS: precedent for "do not assume the other side is fully rational or fully strategic; model bounded recipients and best-respond". PRAXIS's "bottlenecks/attention limits" is a different kind of boundedness (capacity, not reasoning depth), which cognitive hierarchy does not cover.
- Verification: search-result summary of the EconPapers abstract. Page not fetched directly; full text not read.

## 8. Cooperative inverse reinforcement learning (assistance games)

- Authors: Dylan Hadfield-Menell, Anca Dragan, Pieter Abbeel, Stuart Russell
- Venue/date: Advances in Neural Information Processing Systems 29 (NIPS 2016). arXiv:1606.03137 (v1 9 June 2016).
- URL: https://arxiv.org/abs/1606.03137 ; https://papers.nips.cc/paper/6420-cooperative-inverse-reinforcement-learning
- Represented: a two-player game in which human and robot share the human's reward function, unknown to the robot.
- Inferred: the human's reward parameters, from the human's behaviour.
- Action selection: optimal joint policy, computed by reduction to a POMDP; optimal behaviour includes active teaching, active learning and communication.
- Recipients modelled: the principal (the human being helped) is modelled, and the human is modelled as anticipating the robot. Third parties who receive the robot's actions are not.
- Institutional workflow: no.
- Data regime: formal; an approximate algorithm is derived. Experiments NOT VERIFIED.
- Generalisation: NOT VERIFIED.
- Main results: theoretical (reduction to POMDP; acting as if alone is suboptimal).
- Does not solve: the people on the receiving end of the assistant's actions on the principal's behalf.
- Overlap with PRAXIS: covers the PRAXIS agent-to-user relationship (uncertainty about what the user wants; querying the user as an information-gathering action). It does not cover the agent-to-recipient relationship. PRAXIS sits where an assistance game (user) meets an I-POMDP (recipients).
- Verification: arXiv abstract page and NeurIPS proceedings abstract page fetched (summaries). Full text not read.

## 9. Pragmatic instruction following and goal assistance via cooperative language-guided inverse planning (CLIPS)

- Authors: Tan Zhi-Xuan, Lance Ying, Vikash Mansinghka, Joshua B. Tenenbaum
- Venue/date: AAMAS 2024. arXiv:2402.17930 (27 February 2024).
- URL: https://arxiv.org/abs/2402.17930
- Represented: the human as a cooperative planner who communicates joint plans; goals as latent variables.
- Inferred: posterior over the human's goal from both actions and language; an LLM scores the likelihood of an instruction given a hypothesised plan.
- Action selection: the assistant acts to minimise expected goal-achievement cost under the goal posterior.
- Recipients modelled: the principal only.
- Institutional workflow: no.
- Data regime: two cooperative planning domains (Doors, Keys & Gems; VirtualHome). Symbolic planner plus LLM likelihood; no training reported in the abstract.
- Generalisation: NOT VERIFIED beyond the two domains.
- Main results: abstract states CLIPS outperforms GPT-4V, LLM-based literal instruction following and unimodal inverse planning in accuracy and helpfulness, and matches human raters closely. No numbers in the abstract.
- Does not solve: open-ended domains without a symbolic planner; third-party recipients.
- Overlap with PRAXIS: a working "LLM + Bayesian inverse planning, then expected-cost action selection under uncertainty" system. It is the template for PRAXIS's architecture with the hand-written planner domain replaced by an LLM-proposed situation model.
- Verification: arXiv abstract page fetched (summary). Full text not read.

## 10. How FaR are large language models from agents with theory-of-mind? (Thinking for Doing, T4D; Foresee and Reflect)

- Authors: Pei Zhou, Aman Madaan, Srividya Pranavi Potharaju, Aditya Gupta, Kevin R. McKee, Ari Holtzman, Jay Pujara, Xiang Ren, Swaroop Mishra, Aida Nematzadeh, Shyam Upadhyay, Manaal Faruqui
- Venue/date: arXiv:2310.03051, 4 October 2023, listed as preprint. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2310.03051
- Represented: nothing persistent. FaR is a zero-shot prompt structure: Foresee (for each character, likely future actions and the challenges they will face) then Reflect (for each challenge, would providing information now help).
- Inferred: implicitly, which character holds a false belief; the question never asks for it.
- Action selection: multiple choice over whom to inform (characters plus "None of the above").
- Recipients modelled: yes in a thin sense: the person who would receive the information, and whether they benefit.
- Institutional workflow: no. Sally-Anne style stories about object locations.
- Data regime: about 500 stories converted from ToMi; zero-shot; single call, temperature 0.
- Generalisation: tested. Three story-structure variants (100 stories each) and a Faux Pas set (20 stories) reframed as whom to give emotional support.
- Main results: ToMi vs T4D accuracy: GPT-4 93 vs 50; GPT-3.5-turbo 74 vs 15; PaLM 2-S 87 vs 16; PaLM 2-L 87 vs 30; random 26; human 90 on T4D. FaR raises GPT-4 on T4D from 50.2 to 71.4. Ablations: without Foresee 53.2, without Reflect 59.7, noisy Foresee 42. Faux Pas, GPT-4: base 31, CoT 39, ToT 36, Self-Ask 43, few-shot 41, FaR 76. FaR is not uniformly best on the structure variants (e.g. GPT-4 on D1: CoT 71 vs FaR 56).
- Does not solve: the action is "tell someone a fact"; no costs, no risk, no competing recipients, no process on the receiving side, templated stories, performance collapses below baseline when the foresight is wrong.
- Overlap with PRAXIS: this paper already owns the PRAXIS problem statement: models can do the inference but fail to turn it into the right action, and a "predict others' futures, then evaluate my actions against them" scaffold helps. PRAXIS's framing sentence is T4D's framing sentence with "institutional situation" substituted for "false belief". PRAXIS must cite it as the origin of the knowing-versus-doing gap and differentiate on what is modelled, not on the gap.
- Verification: arXiv abstract page and arXiv HTML full text fetched (summaries). Per-method numbers that appear only in Figure 5 were not readable and are omitted.

## 11. Think twice: perspective-taking improves large language models' theory-of-mind capabilities (SimToM)

- Authors: Alex Wilf, Sihyun Shawn Lee, Paul Pu Liang, Louis-Philippe Morency
- Venue/date: arXiv:2311.10227, 16 November 2023. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2311.10227
- Represented: a filtered context containing only what the target character knows.
- Inferred: the character's mental state, answered from the filtered context.
- Action selection: none; question answering.
- Recipients modelled: no. Institutional workflow: no.
- Data regime: zero-shot two-stage prompting, no training.
- Generalisation: NOT VERIFIED.
- Main results: abstract claims substantial improvement over existing methods on ToM benchmarks; no numbers in the abstract and none read.
- Does not solve: acting.
- Overlap with PRAXIS: a component only. "First restrict to what the recipient can see, then predict" is the perspective-taking step PRAXIS needs inside its recipient simulation (a recruiter sees the application, not the applicant's intentions).
- Verification: arXiv abstract page only.

## 12. MMToM-QA: multimodal theory of mind question answering (BIP-ALM)

- Authors: Chuanyang Jin, Yutong Wu, Jing Cao, Jiannan Xiang, Yen-Ling Kuo, Zhiting Hu, Tomer Ullman, Antonio Torralba, Joshua B. Tenenbaum, Tianmin Shu
- Venue/date: ACL 2024. arXiv:2401.08743 (16 January 2024; v2 15 June 2024).
- URL: https://arxiv.org/abs/2401.08743
- Represented: unified symbolic representation of a person's activity in a household from video and text.
- Inferred: goals and beliefs, by Bayesian inverse planning with a language model supplying likelihoods.
- Action selection: none; question answering.
- Recipients modelled: no. Institutional workflow: no.
- Data regime: benchmark of household activities; details of any fine-tuning NOT VERIFIED.
- Generalisation: NOT VERIFIED.
- Main results: abstract says large language and multimodal models lack robust ToM and BIP-ALM shows promising results; no numbers in the abstract. From the AutoToM page (item 13): BIP-ALM averages 42.10 across that paper's five benchmarks.
- Does not solve: acting; domains beyond household object search.
- Overlap with PRAXIS: the first widely cited "LLM as likelihood inside Bayesian inverse planning" hybrid. PRAXIS's inference step is in this family.
- Verification: arXiv abstract page only.

## 13. AutoToM: scaling model-based mental inference via automated agent modeling

- Authors: Zhining Zhang, Chuanyang Jin, Mung Yao Jia, Shunchi Zhang, Tianmin Shu
- Venue/date: NeurIPS 2025 (Spotlight). arXiv:2502.15676 (v1 21 February 2025; v3 14 January 2026).
- URL: https://arxiv.org/abs/2502.15676
- Represented: an agent model assembled automatically from state, action, utterance (observable) and observation, belief, goal (latent); higher-order reasoning through interactive POMDP states at arbitrary depth.
- Inferred: posterior over the queried mental variable by Bayesian inverse planning, with an LLM proposing hypotheses and estimating local conditionals. The model itself is refined under uncertainty: add a mental variable or an earlier timestep when it buys enough posterior certainty (utility = negative entropy minus 0.02 per latent variable).
- Action selection: mostly none (QA). One embodied experiment: goal posterior tracked by sequential Monte Carlo is passed to an existing uncertainty-aware helping planner.
- Recipients modelled: the person being helped. Institutional workflow: no.
- Data regime: inference-time only with a GPT-4o backend.
- Generalisation: tested across five benchmarks from different domains without per-domain hand-built models.
- Main results: average accuracy 82.43 vs GPT-4o 63.39, o3-mini-high 73.94, Gemini 2.0 Flash Thinking 74.18, DeepSeek-R1 69.05, LIMP 48.94, BIP-ALM 42.10. Not best on every benchmark (ToMi 88.30 vs SymbolicToM 98.60; Hi-ToM 72.50 vs o3-mini-high 75.00). Online Watch-And-Help speedup: AutoToM 27.7%, GPT-4o 6.8%, random goal 6.3% (20 episodes, 4 task categories).
- Does not solve: variables beyond beliefs/goals/observations; cost is high; model adjustment can miss relevant variables.
- Overlap with PRAXIS: heavy on method. "The agent infers an explicit latent model, automatically decides which latent variables the situation needs, and refines under uncertainty" is AutoToM. PRAXIS's W is an AutoToM agent model with extra variable types (workflow stage, capacity, norm). If PRAXIS only adds variable names to this search space, a reviewer will call it AutoToM with a different ontology; it needs to show those variables change decisions that mental variables alone get wrong.
- Verification: arXiv abstract page and arXiv HTML fetched; only the first 100,000 of 147,857 characters were read.

## 14. Hypothetical Minds: scaffolding theory of mind for multi-agent tasks with large language models

- Authors: Logan Cross, Violet Xiang, Agam Bhatia, Daniel L.K. Yamins, Nick Haber
- Venue/date: arXiv:2407.07086 (9 July 2024; v2 12 December 2024). Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2407.07086
- Represented: natural-language hypotheses about another agent's latent strategy, each with a scalar value.
- Inferred: which hypothesis predicts the other agent's behaviour. Each hypothesis predicts the next behaviour; value updated by a Rescorla-Wagner rule (reward +1/-1, learning rate 0.3); a hypothesis is validated above 0.7; top-k (default 5) kept and refined.
- Action selection: an LLM writes a high-level plan conditioned on the best hypothesis; a subgoal module and hard-coded planner execute it.
- Recipients modelled: yes; the plan is a response to the inferred strategy of the other players.
- Institutional workflow: no. Embodied matrix-game-like environments.
- Data regime: online, within-episode, from a handful of observed interactions; no training of the LLM. Game rules are hand-encoded in prompts.
- Generalisation: opponents' strategies are not given and must be inferred online across 30 Melting Pot scenarios in four substrates; no transfer to new environments without manual prompt work.
- Main results: e.g. Running With Scissors Repeated scenario 0: HM 50.8, Reflexion 21.0, ReAct -1.0; Collaborative Cooking with skilled partner: HM 628.3, PlanReAct 402.9, PPO 244.0. Best on 6 of 8 arena scenarios. In Prisoner's Dilemma the RL baseline OPRE is better overall (scenario 1: 102.5 vs 78.7).
- Does not solve: environments whose rules are not hand-written; cost (about $10 and 45 minutes per 1,000-step GPT-4 episode).
- Overlap with PRAXIS: this is PRAXIS's "updates from very few observations" mechanism, already built: propose explicit hypotheses about the other party, score them by predictive success, act on the best. PRAXIS cannot claim hypothesise-predict-score-refine as novel.
- Verification: arXiv abstract page and arXiv HTML fetched; first 100,000 of 145,526 characters read.

## 15. Language models as agent models

- Authors: Jacob Andreas
- Venue/date: arXiv:2212.01681, 3 December 2022. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2212.01681
- Represented: position paper. Claim: language models infer properties (communicative intentions, beliefs, goals) of the agent likely to have produced a context.
- Inferred / action selection: not a method.
- Recipients modelled: no. Institutional workflow: no.
- Data regime, generalisation, results: none; a survey-style argument.
- Does not solve: anything operational.
- Overlap with PRAXIS: the licence for PRAXIS's assumption that an LLM can serve as a prior over what a kind of person (or role) would do. Background, not a threat.
- Verification: arXiv abstract page only.

## 16. SOTOPIA: interactive evaluation for social intelligence in language agents

- Authors: Xuhui Zhou, Hao Zhu, Leena Mathur, Ruohong Zhang, Haofei Yu, Zhengyang Qi, Louis-Philippe Morency, Yonatan Bisk, Daniel Fried, Graham Neubig, Maarten Sap
- Venue/date: arXiv:2310.11667 (18 October 2023; v2 22 March 2024), listed as preprint. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2310.11667
- Represented: role-play scenarios with characters and private social goals; a multi-dimensional evaluation (SOTOPIA-Eval).
- Inferred: nothing by the benchmark itself.
- Action selection: whatever the evaluated agent does.
- Recipients modelled: not by the benchmark; the other party is another LLM or a human.
- Institutional workflow: no; dyadic interaction.
- Data regime: evaluation environment.
- Generalisation: a harder subset (SOTOPIA-hard) is identified.
- Main results: abstract states GPT-4 has significantly lower goal completion than humans on the hard subset. No numbers in the abstract.
- Does not solve: consequences outside the conversation; outcomes are judged by a model, not realised in the world.
- Overlap with PRAXIS: the default evaluation venue that reviewers will ask about. It has no institutional process, so PRAXIS's distinctive claim cannot be tested there; PRAXIS needs its own benchmark and should expect "why not Sotopia?".
- Verification: arXiv abstract page only.

## 17. Social world models (S3AP; Foresee and Act)

- Authors: Xuhui Zhou, Jiarui Liu, Akhila Yerukola, Hyunwoo Kim, Maarten Sap
- Venue/date: arXiv:2509.00559 (30 August 2025; v2 29 January 2026). A NeurIPS 2025 virtual-site listing with this title appeared in search results; the paper page itself does not state a venue. Venue: NOT VERIFIED.
- URL: https://arxiv.org/abs/2509.00559
- Represented: S3AP, a per-timestep JSON structure with environment state, each agent's observations, each agent's actions, and tagged mental states (beliefs, emotions) not visible to others. Formulated as a Dec-POMDP-like model.
- Inferred: the structured social state, parsed from free text by an LLM with a task-general prompt.
- Action selection: "Foresee and Act": sample a candidate action, have an LLM predict the next social state including mental states, then generate a refined action given that simulated outcome. One-step lookahead; as described it refines one candidate, it does not rank several.
- Recipients modelled: yes; the interlocutor's next mental state is predicted.
- Institutional workflow: no. Norms are mentioned as a limitation, not modelled.
- Data regime: zero-shot, inference-time only, off-the-shelf LLMs.
- Generalisation: across several ToM benchmarks and SOTOPIA-hard; not to new kinds of situation.
- Main results: FANToM, o1: 0.415 to 0.623. ConfAIde average 0.839 to 0.861. SOTOPIA-hard: abstract claims up to +18%; text gives about 6.34 vs 6.01 for GPT-4.1 with/without the world model (the summary flagged the pairing as ambiguous). Larger gains in competitive than cooperative settings (100 simulations each). 79.7% of 64 analysed ParaToMi errors came from parsing failures.
- Does not solve: multi-step rollouts (only one step tested); learned representations; institutions; outcomes are LLM-judged.
- Overlap with PRAXIS: the closest single LLM paper in this slice. "Build an explicit structured model of the social situation, simulate what happens to the other parties if I take this action, then act" is exactly PRAXIS's pipeline, published, with a name ("social world model") that PRAXIS's W will be read as. Differences that survive: S3AP's ontology is state/observation/action/mental state of individuals; PRAXIS's is roles, incentives, process stages, capacity. PRAXIS compares several actions by expected outcome and cost; this refines one.
- Verification: arXiv HTML v2 fetched (summary of full page; length not flagged as truncated). Exact SOTOPIA figures are in a figure and were not read.

## 18. Infusing theory of mind into socially intelligent LLM agents (ToMA)

- Authors: EunJeong Hwang, Yuwei Yin, Giuseppe Carenini, Peter West, Vered Shwartz
- Venue/date: arXiv:2509.22887 (26 September 2025; v2 11 April 2026). Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2509.22887
- Represented: free-text mental-state hypotheses covering at least three of beliefs, desires, intentions, emotions, knowledge, about the agent itself and its first-order beliefs about the partner.
- Inferred: the partner's mental state, generated between turns.
- Action selection: at training time, for each context generate 2 mental-state hypotheses x 2 utterances, roll each out for up to four further turns against a frozen partner model, score goal achievement with an LLM judge, keep pairs scoring 9 or more, and fine-tune (LoRA) small models on context -> mental state and context + mental state -> utterance. At test time the tuned model emits a mental state then an utterance.
- Recipients modelled: yes, the single dialogue partner.
- Institutional workflow: no.
- Data regime: 500 Sotopia-Pi episodes as contexts; final number of training pairs not stated in the part read.
- Generalisation: across judges, partner sizes, conversation types and a second backbone, all inside Sotopia.
- Main results (average of relationship/knowledge/goal, all split): Qwen2.5-3B base 3.17, base + mental states 3.65, ToMA 4.41; Llama3.1-8B base 3.82, ToMA 5.15. Reported gains up to 18.9% (3B) and 6.9% (7B) over the best base variant.
- Does not solve: no ground truth for mental states; LLM judges; small human validation (5 instances per model, 3 annotators); nothing outside Sotopia.
- Overlap with PRAXIS: "simulate forward what my candidate action leads to, keep the mental models that produce good outcomes" is here, amortised into weights. If PRAXIS distils its simulation into a policy it will look like ToMA with a different latent.
- Verification: arXiv abstract page and arXiv HTML v2 fetched; first 100,000 of 140,559 characters read.

## 19. ToM-agent: large language models as theory of mind aware generative agents with counterfactual reflection

- Authors: Bo Yang, Jiaxian Guo, Yusuke Iwasawa, Yutaka Matsuo
- Venue/date: arXiv:2501.15355, 26 January 2025. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2501.15355
- Represented: top-3 belief-desire-intention sets about the counterpart, each with a confidence, summing to 100%.
- Inferred: the counterpart's BDI (first order) and whether the counterpart has understood the agent (second order).
- Action selection: reply generated from own BDI and history; the tracker predicts the counterpart's next utterance from the top BDI, compares with the real one, and revises BDI and confidences ("counterfactual reflection").
- Recipients modelled: yes, one interlocutor, with prediction-error-driven updating.
- Institutional workflow: no.
- Data regime: two LLM agents role-playing on Empathetic Dialogue and Persuasion Dialogue, 100 sampled dialogues, up to 10 turns. No training.
- Generalisation: two datasets, two OpenAI models only.
- Main results: GPT-4, Empathetic: average turns 6.53 to 5.80, success 0.43 to 0.55. GPT-4, Persuasion: turns 5.51 to 5.25, success 0.45 to 0.55. Second-order results are mixed.
- Does not solve: small samples, no significance tests, ground truth defined by prompt, two-party only.
- Overlap with PRAXIS: "explicit hypotheses with confidence about the other party, updated from the gap between predicted and observed response" is PRAXIS's evidence + uncertainty + update-from-few-observations, for a single mind.
- Verification: arXiv HTML v1 fetched (summary of full page).

## 20. Improving interpersonal communication by simulating audiences with language models (Explore-Generate-Simulate, EGS)

- Authors: Ryan Liu, Howard Yen, Raja Marjieh, Thomas L. Griffiths, Ranjay Krishna
- Venue/date: arXiv:2311.00687 (1 November 2023; v2 3 November 2023). A CogSci 2025 proceedings version appeared in search results (title there reads "...with Large Language Models"); I did not open it, so venue is NOT VERIFIED.
- URL: https://arxiv.org/abs/2311.00687 ; code https://github.com/theryanl/egs (listed, not opened)
- Represented: a scenario in which a person communicates with an audience to reach a goal; a set of advice; candidate messages; simulated audience members.
- Inferred: nothing persistent; audience reactions are simulated by the LLM taking the audience's perspective.
- Action selection: generate candidates conditioned on subsets of advice, simulate reactions from various audiences, choose the candidate (and advice) the simulated audiences respond to best.
- Recipients modelled: yes; this is the purest "simulate the recipient before sending" method found.
- Institutional workflow: no. Audiences are people reacting to a message, not a process handling it.
- Data regime: zero-shot LLM pipeline; eight scenarios spanning ten fundamental processes of interpersonal communication; human evaluation.
- Generalisation: applied to real scenarios taken from web forums.
- Main results: chosen candidate preferred by human raters over baselines including Chain-of-Thought; audience simulations reached reasonably high agreement with human raters in 5 of 8 scenarios. No further numbers read.
- Does not solve: simulation disagreed with humans in 3 of 8 scenarios; one-shot message selection, no update from the real response, no costs or risk, no process beyond the reader's reaction.
- Overlap with PRAXIS: direct on "predict what each available action causes the receiving people to do, pick the best". For any PRAXIS task where the action is a message and the recipient is a person, EGS is the baseline to beat. PRAXIS differs in that the simulated recipient is a process (who sees it, when, with how much attention, what they do next) and the action set includes not sending, sending elsewhere, or doing something else first.
- Verification: arXiv abstract page fetched (summary) and a search-result summary. The Princeton PDF fetch returned unreadable binary; full text not read.

## 21. Sotopia-ToM: evaluating information management in multi-agent interaction with theory of mind

- Authors: Yashwanth YS, Ruichen Wang, Shihua Zeng, Xuhui Zhou, Koichi Onoue, Vasudha Varadarajan, Maarten Sap
- Venue/date: arXiv:2605.02307, 4 May 2026. Preprint.
- URL: https://arxiv.org/abs/2605.02307
- Represented: 160 human-reviewed scenarios in eight sectors (20 each), 3 to 5 agents with organisational roles, private facts tagged public/private, per-agent sharing policies, public and direct-message channels, up to 60 turns.
- Inferred: by the ToM-Coach baseline, a per-turn analysis of what each other agent knows, wants and thinks of the focal agent; by ToM-Belief, a persistent belief state per agent plus sharing-progress and privacy-risk logs.
- Action selection: what to disclose, to whom, through which channel; what to ask and whom.
- Recipients modelled: yes, each other agent's knowledge and wants.
- Institutional workflow: partly. Roles (Manager, HR, Finance) and a map of which role owns which knowledge. No sequential process dependencies or approval chains, per the summary of the part read.
- Data regime: evaluation benchmark, LLM-generated scenarios, GPT-5.2 judge.
- Generalisation: across sectors and models.
- Main results: best configuration GPT-5 (high reasoning) + ToM-Coach, information-management score 0.62; GPT-4o from 0.15 to 0.40 with ToM-Belief; inquiry alignment weakest metric (about 0.13 to 0.32); GPT-4o privacy violation rate about 9.2% to 1.9% in the main table (abstract says 9.9% to 2.2%).
- Does not solve: knowing when and whom to ask remains poor; no process structure; LLM-judged.
- Overlap with PRAXIS: the nearest thing to an organisational setting in this slice, and it supports PRAXIS's premise (agents misroute actions inside organisations). It also weakens "nobody has looked at roles": roles and routing are here. What is absent is the workflow: what happens to an action after it lands with a role.
- Verification: arXiv HTML v1 fetched; first 100,000 of 135,761 characters read.

## 22. Theory of mind and persuasion beyond conversation: assessing the capacity of LLMs to induce belief states via planning and action (NCP-ToM)

- Authors: Ben Slater, Matteo G. Mecattaf, Lucy G. Cheke, John Burden, Winnie Street
- Venue/date: arXiv:2606.31916, 30 June 2026. Preprint.
- URL: https://arxiv.org/abs/2606.31916
- Represented: belief-state goals over other characters; a world of rooms and objects.
- Inferred: what each character will come to believe given what they witness.
- Action selection: the model plans physical actions (move objects, direct characters into rooms) to bring about target beliefs. Method details NOT VERIFIED.
- Recipients modelled: yes, the characters whose beliefs are to be induced.
- Institutional workflow: no.
- Data regime: evaluation; six frontier models and human participants, 600 task instances.
- Generalisation: NOT VERIFIED.
- Main results: GPT-5 succeeded on about 80% of tasks and was the only model above humans, but less robust across contexts; all models and humans did better inducing true than false beliefs.
- Does not solve: beliefs about object locations only.
- Overlap with PRAXIS: confirms the field has moved from "ToM for answering" to "ToM for acting via non-verbal action" by mid-2026, and that the best model is at or above human level on toy versions. PRAXIS cannot rest on "LLMs cannot act on models of others" in general; it must show the failure specifically where the recipient is a process.
- Verification: arXiv abstract page only.

## 23. Preference estimation via opponent modeling in multi-agent negotiation

- Authors: Yuta Konishi, Kento Yamamoto, Eisuke Sonomoto, Rikuho Takeda, Ryo Furukawa, Yusuke Muraki, Takafumi Shimizu, Kazuma Fukumura, Yuya Kanemoto, Takayuki Ito, Shiyao Ding
- Venue/date: Findings of ACL 2026 (as stated in arXiv comments). arXiv:2604.15687, 17 April 2026.
- URL: https://arxiv.org/abs/2604.15687
- Represented: a structured Bayesian opponent model over opponents' preferences in multi-party, multi-issue negotiation.
- Inferred: opponents' preferences; an LLM converts qualitative cues in utterances into probabilities for belief updating.
- Action selection: NOT VERIFIED (the abstract says only that beliefs are tracked).
- Recipients modelled: yes, several opponents.
- Institutional workflow: no.
- Data regime: a multi-party benchmark; details NOT VERIFIED.
- Generalisation: NOT VERIFIED.
- Main results: abstract claims improved full-agreement rate and preference-estimation accuracy; no numbers.
- Does not solve: NOT VERIFIED.
- Overlap with PRAXIS: an instance of "LLM turns soft language evidence into explicit Bayesian beliefs about several other parties", i.e. PRAXIS's evidence + uncertainty component in a strategic setting. Other 2026 negotiation papers surfaced in search (arXiv:2605.04507 on distilling Bayesian belief states; arXiv:2602.19309 on best-of-N selection against a simulated opponent; arXiv:2411.05990) were NOT opened and are NOT VERIFIED.
- Verification: arXiv abstract page only.

## 24. Value of information: a framework for human-agent communication

- Authors: Yijiang River Dong, Tiancheng Hu, Zheng Hui, Caiqi Zhang, Ivan Vulić, Andreea Bobu, Nigel Collier
- Venue/date: arXiv:2601.06407, 10 January 2026. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2601.06407
- Represented: the user's latent intent; utility of acting under each intent; cost of asking.
- Inferred: expected utility gain from asking a candidate question.
- Action selection: ask only when expected gain exceeds the cognitive cost to the user; otherwise act. Inference-time, no tuning.
- Recipients modelled: the user only. Institutional workflow: no.
- Data regime: four domains (20 Questions, medical diagnosis, flight booking, e-commerce).
- Generalisation: across those four domains.
- Main results: matches or exceeds the best manually tuned baselines; up to 1.36 utility points higher in high-cost settings.
- Does not solve: uncertainty about third parties rather than about the user.
- Overlap with PRAXIS: PRAXIS's "ask a human only when the answer would change the decision" is this, published. Related titles seen in search and NOT opened: "Rational Clarification by Assistive Agents via Value-of-Information Reasoning" (NeurIPS 2026 listing), arXiv:2606.03135, arXiv:2511.08798. In PRAXIS the uncertainty being priced is about W (the institution) rather than the user's intent; that is a change of variable, not a new principle.
- Verification: arXiv abstract page only.

---

## Component-by-component coverage of PRAXIS

| PRAXIS component | Already covered by | Residual |
|---|---|---|
| Executable is not the same as sensible; inference does not become action | T4D (10); legibility / showing vs doing (5); NCP-ToM (22) | None as a general claim. Only the institutional version. |
| Explicit latent model of other parties | Inverse planning (1-3); I-POMDP (6); AutoToM (13); S3AP (17); ToM-agent (19) | The ontology: roles, process stages, capacity, norms. |
| Incentives of people | Naive utility calculus (3); CIRL (8); negotiation opponent models (23) | None. |
| Predict recipients' response to each of my actions | RSA (4); I-POMDP (6); cognitive hierarchy (7); EGS (20); SWM (17); ToMA (18) | Response of a process rather than of a mind. |
| Choose best expected outcome net of cost and risk | I-POMDP (6); CLIPS (9); EGS (20) | None as a rule. |
| Update from very few observations | Hypothetical Minds (14); ToM-agent (19); Bayesian updating generally | Transfer of a learned institutional prior to an unseen institution. Not tested by anything here. |
| Ask only when the answer changes the decision | VoI (24) | None. |
| Recipient-side workflow, bottlenecks, attention limits | Nothing in this slice. Sotopia-ToM (21) has roles and routing only. | Open within this slice. |
| Counterfactual flexibility | Any explicit-model method gives it by construction; T4D tests OOD story structures | Weak as a standalone novelty claim. |

## What a hostile reviewer will write

"This is an interactive POMDP with an LLM proposing the models of others, as in AutoToM and Social World Models, evaluated on a new domain." To survive that, PRAXIS needs a result these methods cannot produce: cases where an agent with a correct model of every individual's beliefs and goals still picks the wrong action because the outcome is determined by process structure (queue position, screening stage, who actually reads what, capacity), and where adding workflow variables fixes it. Baselines should include EGS, Foresee-and-Act with S3AP, and an AutoToM-style mental-variable-only model.

## Not verified / gaps

- Baker et al. 2017: metadata only; no content read.
- Naive utility calculus, Frank & Goodman 2012, Goodman & Frank 2016, Camerer et al. 2004, Dragan et al. 2013: search-result summaries or metadata records only.
- Peer-reviewed venues for T4D, SimToM, Hypothetical Minds, Language Models as Agent Models, SOTOPIA, Social World Models, ToMA, ToM-agent, EGS: not confirmed on pages read.
- Numbers shown only in figures (T4D per-method bars, SWM SOTOPIA bars) were not read.
- Four long HTML pages were read only to 100,000 characters (items 13, 14, 18, 21).
- The arXiv MCP server failed to connect; all arXiv access was through web fetch.
- Not searched in this slice: process mining, organisational behaviour, queueing, market/mechanism design, hiring-pipeline audit studies. The "recipient-side workflow" novelty claim depends on those and is untested by this audit.
