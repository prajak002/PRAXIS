# D — Decision theory toolbox and hiring-channel evidence (literature audit for PRAXIS)

Audit date: 2026-12-16. Every record was checked against a web page or PDF on this date; the "Verification" line says which and how deeply. Anything not confirmed on a page I read is marked NOT VERIFIED. Depth vocabulary:

- **abstract** = arXiv/publisher/repository abstract page read (via a summarising fetch tool; wording below is paraphrase unless in quotes).
- **full-text grep** = PDF downloaded, converted to text, specific passages located and read; the rest of the paper NOT read.
- **search snippet** = bibliographic details and claims confirmed only from search-engine result summaries of the cited pages; primary text not opened.

No paper here was read cover to cover. Books (Raiffa & Schlaifer, Schank & Abelson, Simon's chapter) and paywalled classics (Howard, Spence, Zahavi, Thompson) were confirmed bibliographically only; what they "give us" is stated from standard knowledge of these works and flagged as such.

---

# PART 1 — Formal and conceptual toolbox

## 1.1 Bayes-adaptive MDPs / Bayesian RL

### 1.1a Duff (2002) — canonical BAMDP reference
- **Title:** Optimal Learning: Computational Procedures for Bayes-Adaptive Markov Decision Processes
- **Authors:** Michael O'Gordon Duff
- **Venue/date:** PhD thesis, University of Massachusetts Amherst, 2002
- **URL:** https://scholarworks.umass.edu/dissertations/AAI3039353 (record URL as reported by search; not opened)
- **Key claim:** Acting optimally under uncertainty about the MDP is itself an MDP over "hyperstates" (physical state + posterior over models). The Bayes-optimal policy trades exploration and exploitation exactly, but is computationally intractable; the thesis offers Monte-Carlo and function-approximation procedures that keep the full Bayesian formulation.
- **Assumptions:** a correctly specified prior over a known model class; a known reward function/utility; exact Bayesian updating; discounted or finite horizon.
- **Limitations:** intractable beyond tiny problems; optimality is relative to the prior, so a misspecified prior gives no guarantee.
- **Relevance to PRAXIS:** this is the cleanest formal object PRAXIS reduces to: latent "situation type" = unknown MDP parameter, situation model = belief state, "ask a human" = an information-gathering action with a cost.
- **Verification:** search snippet only (thesis record and abstract summary). Thesis text NOT read.

### 1.1b Ghavamzadeh, Mannor, Pineau & Tamar (2015) — survey
- **Title:** Bayesian Reinforcement Learning: A Survey
- **Authors:** Mohammad Ghavamzadeh, Shie Mannor, Joelle Pineau, Aviv Tamar
- **Venue/date:** Foundations and Trends in Machine Learning 8(5-6):359-492, 2015; arXiv 1609.04436 (14 Sep 2016)
- **URL:** https://arxiv.org/abs/1609.04436
- **Key claim:** surveys Bayesian methods for bandits, model-based RL (priors over MDP parameters) and model-free RL (priors over value functions/policies). States two benefits of the Bayesian view: principled uncertainty-driven exploration, and a principled way to inject prior knowledge.
- **Limitations:** survey; pre-LLM; says nothing about priors expressed in natural language.
- **Relevance:** reference for the vocabulary (BAMDP, Bayes-optimal vs. PSRL, Bayesian regret). "Generic pragmatic priors" are exactly the "inject prior knowledge" benefit.
- **Verification:** arXiv abstract page read (abstract).

### 1.1c LLM-era use: Liu et al. (2024), RAFA
- **Title:** Reason for Future, Act for Now: A Principled Framework for Autonomous LLM Agents with Provable Sample Efficiency
- **Authors:** Zhihan Liu, Hao Hu, Shenao Zhang, Hongyi Guo, Shuqi Ke, Boyi Liu, Zhaoran Wang
- **Venue/date:** ICML 2024; arXiv 2309.17382 (v1 29 Sep 2023, v3 24 Jun 2024)
- **URL:** https://arxiv.org/abs/2309.17382
- **Key claim:** casts LLM-agent reasoning as learning and planning in a Bayesian adaptive MDP: update a posterior over the unknown environment from a memory buffer in-context, plan a multi-step trajectory, execute only the first action, replan. Proves a sqrt(T) regret bound.
- **Assumptions:** the regret proof assumes the LLM performs (approximate) Bayesian inference in-context; that assumption is contested by 1.6 below.
- **Limitations:** benchmarks are games/puzzle-type text environments, not social or institutional settings.
- **Relevance:** direct prior art for "LLM agent = BAMDP solver". PRAXIS cannot claim the BAMDP framing as novel; the novelty would have to be the structured social content of the latent variable.
- **Verification:** arXiv abstract page read (abstract).

## 1.2 Posterior sampling

### 1.2a Thompson (1933)
- **Title:** On the Likelihood that One Unknown Probability Exceeds Another in View of the Evidence of Two Samples
- **Authors:** William R. Thompson
- **Venue/date:** Biometrika 25(3/4):285-294, December 1933. DOI 10.1093/biomet/25.3-4.285
- **URL:** https://doi.org/10.1093/biomet/25.3-4.285 (not opened)
- **Key claim:** origin of probability matching / Thompson sampling: choose each option with the probability that it is the best under the posterior.
- **Relevance:** historical anchor only.
- **Verification:** search snippet (bibliographic). Text NOT read.

### 1.2b Russo, Van Roy, Kazerouni, Osband & Wen (2018) — tutorial
- **Title:** A Tutorial on Thompson Sampling
- **Venue/date:** Foundations and Trends in Machine Learning 11(1):1-96, 2018; arXiv 1707.02038
- **URL:** https://arxiv.org/abs/1707.02038
- **Relevance:** standard reference for when posterior sampling works and when it does not. NOT VERIFIED here: its discussion of failure cases (the specific claim that Thompson sampling under-values pure information-gathering actions is from my recollection of the tutorial, not read today).
- **Verification:** search snippet (bibliographic only).

### 1.2c Osband, Russo & Van Roy (2013) — PSRL
- **Title:** (More) Efficient Reinforcement Learning via Posterior Sampling
- **Authors:** Ian Osband, Daniel Russo, Benjamin Van Roy
- **Venue/date:** arXiv 1306.0940 (v1 4 Jun 2013, v5 26 Dec 2013). Published venue NOT VERIFIED on the page read (commonly cited as NeurIPS 2013).
- **URL:** https://arxiv.org/abs/1306.0940
- **Key claim:** at the start of each episode, sample one MDP from the posterior and act optimally for it. Expected (Bayesian) regret bound Õ(τ S sqrt(A T)) for episode length τ, S states, A actions, T time.
- **Assumptions:** finite tabular MDP, fixed-length episodes with resets, prior is correct (regret is in expectation over the prior), many episodes.
- **Limitations:** guarantee is asymptotic in T; says nothing about the 1-5 observation regime PRAXIS cares about. Requires repeated episodes of the same environment.
- **Relevance:** "sample one coherent situation hypothesis and act on it" is a cheap approximation to the Bayes-adaptive ideal and a natural ablation.
- **Verification:** arXiv abstract page read (abstract).

### 1.2d LLM-era use: Arumugam & Griffiths (2025/2026)
- **Title:** Toward Efficient Exploration by Large Language Model Agents
- **Authors:** Dilip Arumugam, Thomas L. Griffiths
- **Venue/date:** ICLR 2026 (per arXiv comments); arXiv 2504.20997 (v1 29 Apr 2025, v2 7 Feb 2026)
- **URL:** https://arxiv.org/abs/2504.20997
- **Key claim:** rather than hoping an LLM implicitly imitates an RL algorithm via fine-tuning or in-context learning, use LLMs to explicitly implement PSRL (a secondary source describes three LLM roles: posterior sampler, policy for the sampled hypothesis, posterior updater). Reports better results than existing LLM-agent designs on natural-language tasks needing careful exploration.
- **Limitations:** the "posterior" is a text object updated by an LLM, with no guarantee that it is a real posterior; tasks are not social.
- **Relevance:** closest methodological prior art to PRAXIS's "explicit latent situation model, updated from few observations". PRAXIS should cite and compare against this template.
- **Verification:** arXiv abstract page read (abstract). The three-LLM description comes from a search snippet of a 2026 review (arXiv 2602.22523), not from the paper.

## 1.3 Meta-RL as latent task inference

### 1.3a Zintgraf et al. (2020) — VariBAD
- **Title:** VariBAD: A Very Good Method for Bayes-Adaptive Deep RL via Meta-Learning
- **Authors:** Luisa Zintgraf, Kyriacos Shiarlis, Maximilian Igl, Sebastian Schulze, Yarin Gal, Katja Hofmann, Shimon Whiteson
- **Venue/date:** ICLR 2020; arXiv 1910.08348
- **URL:** https://arxiv.org/abs/1910.08348
- **Key claim:** meta-learn approximate inference over a latent task variable and condition the policy on the belief, giving approximately Bayes-adaptive exploration; shown on a gridworld and MuJoCo meta-RL benchmarks.
- **Assumptions:** access to a training distribution of tasks from which the prior is learned; test tasks drawn from the same distribution.
- **Relevance:** shows the "latent task + belief-conditioned policy" architecture. In PRAXIS the task distribution is replaced by the LLM's pretrained prior, which is the unverified step.
- **Verification:** arXiv abstract page read (abstract).

### 1.3b Rakelly et al. (2019) — PEARL
- **Title:** Efficient Off-Policy Meta-Reinforcement Learning via Probabilistic Context Variables
- **Authors:** Kate Rakelly, Aurick Zhou, Deirdre Quillen, Chelsea Finn, Sergey Levine
- **Venue/date:** ICML 2019, PMLR 97:5331-5340; arXiv 1903.08254
- **URL:** https://proceedings.mlr.press/v97/rakelly19a.html
- **Key claim:** infer a probabilistic latent context from a small amount of experience and explore by posterior sampling over it; claims 20-100x better sample efficiency than prior meta-RL on its benchmarks.
- **Relevance:** posterior-sampling counterpart of VariBAD; same caveat about needing a task distribution.
- **Verification:** search snippet (title, venue, abstract-level claims). Page not opened.

## 1.4 Theory-based / structured-prior RL

### 1.4a Tsividis et al. (2021) — EMPA
- **Title:** Human-Level Reinforcement Learning through Theory-Based Modeling, Exploration, and Planning
- **Authors:** Pedro A. Tsividis, Joao Loula, Jake Burga, Nathan Foss, Andres Campero, Thomas Pouncy, Samuel J. Gershman, Joshua B. Tenenbaum
- **Venue/date:** arXiv 2107.12544 (27 Jul 2021); no journal listed on the page
- **URL:** https://arxiv.org/abs/2107.12544
- **Key claim:** an agent that does Bayesian inference over probabilistic generative models written as programs, using human-like intuitive theories (objects, agents, interactions), "closely matches human learning efficiency on a suite of 90 challenging Atari-style video games".
- **Assumptions:** a hand-designed hypothesis language that already contains the right ontology.
- **Limitations:** physical/video-game domains; the theory language is engineered; not peer-review venue confirmed.
- **Relevance:** the strongest argument that few-shot adaptation comes from a structured prior over situation types rather than from a generic learner. PRAXIS's "people/roles, incentives, workflow, bottlenecks, norms" schema is the social analogue of EMPA's theory language. The open question it leaves: who writes the theory language for institutions.
- **Verification:** arXiv abstract page read (abstract).
- **Not covered:** LLM-era "world model as program" work (e.g. program-synthesis world models) was not searched or verified in this slice.

## 1.5 Value of information and when to ask

### 1.5a Howard (1966)
- **Title:** Information Value Theory
- **Authors:** Ronald A. Howard
- **Venue/date:** IEEE Transactions on Systems Science and Cybernetics, vol. SSC-2, no. 1, 1966. Page range NOT VERIFIED: the two sources surfaced by search give pp. 22-34; I have also seen 22-26 cited. Check IEEE Xplore before citing.
- **URL:** NOT VERIFIED (no IEEE Xplore record or DOI was retrieved)
- **Key claim (standard statement, not read today):** the value of an information source is the difference between the expected utility of deciding after observing it and of deciding now. Information has positive value only if some possible observation would change the chosen action. Value of clairvoyance (perfect information) upper-bounds the value of any imperfect source.
- **Assumptions:** a single expected-utility maximiser; known prior, likelihood and utilities; information is free of strategic effects (asking does not itself change the world).
- **Limitations for PRAXIS:** in social settings asking is itself an action with signalling consequences (asking a recruiter a question reveals something), which violates the last assumption. Also requires numeric utilities the agent does not have.
- **Relevance:** PRAXIS's "ask a human only when the answer would change the decision" is Howard's criterion restated. It should be credited as such, not presented as a new principle.
- **Verification:** search snippet (title, journal, year, one-line indexed abstract). Paper NOT read.

### 1.5b Raiffa & Schlaifer (1961) — EVPI / EVSI
- **Title:** Applied Statistical Decision Theory
- **Authors:** Howard Raiffa, Robert Schlaifer
- **Venue/date:** Harvard University (Division of Research, Graduate School of Business Administration), 1961
- **URL:** NOT VERIFIED (no publisher page opened)
- **Key claim (from secondary sources):** preposterior analysis: evaluate an experiment before running it. EVPI = expected gain from learning the true state; it is an upper bound. EVSI = expected gain from a specific imperfect sample; expected net gain of sampling = EVSI minus sampling cost; run the experiment only if that is positive.
- **Assumptions:** as in 1.5a, plus a known sampling distribution for the experiment.
- **Relevance:** gives the exact decision rule for "gather one more observation vs. act": ENGS > 0. Cheap proxy for baselines: EVPI < cost of asking implies never ask.
- **Verification:** search snippet only; the terminology was confirmed from secondary sources (encyclopedia entry and a later paper) and NOT from the book.

### 1.5c Ren et al. (2023) — KnowNo
- **Title:** Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners
- **Authors:** Allen Z. Ren, Anushri Dixit, Alexandra Bodrova, Sumeet Singh, Stephen Tu, Noah Brown, Peng Xu, Leila Takayama, Fei Xia, Jake Varley, Zhenjia Xu, Dorsa Sadigh, Andy Zeng, Anirudha Majumdar
- **Venue/date:** CoRL 2023 (oral); arXiv 2307.01928
- **URL:** https://arxiv.org/abs/2307.01928
- **Key claim:** conformal prediction over an LLM planner's candidate next steps; ask for help when the prediction set has more than one element. Gives a statistical guarantee on task completion while minimising help requests.
- **Assumptions:** exchangeable calibration data from the deployment distribution; a finite multiple-choice action set.
- **Limitations:** triggers on uncertainty about the correct action, not on value of information. It will ask about ambiguities that do not matter for the outcome.
- **Relevance:** the main uncertainty-triggered baseline that a VoI-triggered asker must beat.
- **Verification:** arXiv abstract page read (abstract).

### 1.5d Zhang & Choi (2023)
- **Title:** Clarify When Necessary: Resolving Ambiguity Through Interaction with LMs
- **Authors:** Michael J.Q. Zhang, Eunsol Choi
- **Venue/date:** arXiv 2311.09469 (16 Nov 2023); venue NOT VERIFIED (none on the page)
- **URL:** https://arxiv.org/abs/2311.09469
- **Key claim:** splits clarification into when to ask, what to ask, and answering with the new information. "Intent-sim" estimates entropy over user intents. When clarification is allowed on only 10% of examples, it doubles the gain of random selection. Tasks: QA, machine translation, NLI.
- **Limitations:** single-turn NLP tasks; budgeted asking rather than explicit cost-benefit.
- **Relevance:** baseline for the "when" decision.
- **Verification:** arXiv abstract page read (abstract).

### 1.5e Hu et al. (2024) — Uncertainty of Thoughts
- **Title:** Uncertainty of Thoughts: Uncertainty-Aware Planning Enhances Information Seeking in Large Language Models
- **Authors:** Zhiyuan Hu, Chumin Liu, Xidong Feng, Yilun Zhao, See-Kiong Ng, Anh Tuan Luu, Junxian He, Pang Wei Koh, Bryan Hooi
- **Venue/date:** NeurIPS 2024; arXiv 2402.03271
- **URL:** https://arxiv.org/abs/2402.03271
- **Key claim:** simulate possible futures, score questions by expected information gain, propagate rewards, ask the best question. Average 38.1% improvement in task success over direct prompting across several LLMs on medical diagnosis, troubleshooting and 20 Questions.
- **Limitations:** optimises information gain, not decision value; closed hypothesis sets.
- **Relevance:** information-gain baseline. The gap between information gain and value of information is where PRAXIS's claim lives.
- **Verification:** arXiv abstract page read (abstract).

### 1.5f Handa et al. (2024) — OPEN
- **Title:** Bayesian Preference Elicitation with Language Models
- **Authors:** Kunal Handa, Yarin Gal, Ellie Pavlick, Noah Goodman, Jacob Andreas, Alex Tamkin, Belinda Z. Li
- **Venue/date:** arXiv 2403.05534 (8 Mar 2024); venue NOT VERIFIED
- **URL:** https://arxiv.org/abs/2403.05534
- **Key claim:** the LM proposes features and verbalises questions, while an explicit Bayesian optimal-experimental-design model keeps the belief and selects the question; outperforms pure-LM and pure-BOED elicitation in user studies.
- **Relevance:** evidence for a hybrid design in which the LLM supplies structure and a separate probabilistic module does the updating. Relevant to whether PRAXIS should let the LLM do its own belief arithmetic.
- **Verification:** search snippet (title, authors, date, abstract-level claims). Page not opened.

### 1.5g Li, Kim & Wang (2025) — QuestBench
- **Title:** QuestBench: Can LLMs ask the right question to acquire information in reasoning tasks?
- **Authors:** Belinda Z. Li, Been Kim, Zi Wang
- **Venue/date:** NeurIPS 2025 Datasets and Benchmarks track; arXiv 2503.22674
- **URL:** https://arxiv.org/abs/2503.22674
- **Key claim:** underspecified problems as constraint satisfaction with exactly one missing variable. Models do well on the math variants but reach only 40-50% accuracy on Logic-Q and Planning-Q. Being able to solve the fully specified problem does not imply identifying the right question.
- **Relevance:** negative evidence that strong LLMs spontaneously find the decision-relevant question.
- **Verification:** arXiv abstract page read (abstract).

### 1.5h Grand, Pepe, Tenenbaum & Andreas (2025/2026)
- **Title:** Shoot First, Ask Questions Later? Building Rational Agents that Explore and Act Like People
- **Authors:** Gabriel Grand, Valerio Pepe, Joshua Tenenbaum, Jacob Andreas
- **Venue/date:** ICLR 2026; arXiv 2510.20886. Submission date NOT VERIFIED.
- **URL:** https://arxiv.org/abs/2510.20886
- **Key claim:** in Collaborative Battleship, compared with 42 human players, many LM agents ask uninformative or redundant (zero information gain) questions and mis-pick high-utility actions. Bayesian-inspired inference-time methods raise spotter accuracy by up to 14.7 points absolute and captain expected information gain by up to 0.227 bits.
- **Relevance:** explicit ask-vs-act trade-off with a rational-analysis baseline; closest in spirit to PRAXIS's ask rule, in a non-social game.
- **Verification:** search snippet (arXiv HTML and ICLR pages summarised by the search tool). Page not opened.

### 1.5i Gulati et al. (2026) — clarification timing
- **Title:** Ask Early, Ask Late, Ask Right: When Does Clarification Timing Matter for Long-Horizon Agents?
- **Authors:** Anmol Gulati, Hariom Gupta, Elias Lumer, Sahil Sen, Vamse Kumar Subbiah
- **Venue/date:** arXiv 2605.07937 (8 May 2026); preprint, no venue
- **URL:** https://arxiv.org/abs/2605.07937
- **Key claim:** forced-injection of ground-truth clarifications at controlled points (4 information types, 3 benchmarks, 4 frontier models, 84 task variants, 6,000+ runs). Goal clarification loses nearly all value after about 10% of execution (pass@3 from 0.78 to baseline); input clarification keeps value to about 50%. Asking after mid-trajectory is worse than never asking. In 300 unscripted sessions no frontier model asked inside the optimal window; behaviour ranged from over-asking (52% of sessions) to never asking.
- **Limitations:** preprint, not peer reviewed; coding/agent benchmarks.
- **Relevance:** direct evidence that current frontier agents mis-time asking, and that the value of a question is time-dependent, which a static "would it change the decision" rule misses.
- **Verification:** arXiv abstract page read (abstract).

### 1.5j Wang, Liu & Wang (2026) — asking under limited human attention
- **Title:** When Should AI Agents Ask? Clarification Requests Under Limited Human Attention
- **Authors:** Hanzhao Wang, Shengjie Liu, Zhengchao Wang
- **Venue/date:** arXiv 2610.41129 (30 Oct 2026); preprint
- **URL:** https://arxiv.org/abs/2610.41129
- **Key claim:** dynamic-programming model where agents can search, ask, or keep working, sharing one human with limited attention. Whether to ask depends on more than the agent's own uncertainty. Pairwise Coordination Policy is optimal with at most two unresolved requirements and within 2x of optimal when all must be resolved by the human; 0.07% mean gap on 864 synthetic cases; 18-31% cost reduction against three standard ask rules.
- **Relevance:** formalises the human's attention as the scarce resource (Simon, 1.8c) on the asking side. PRAXIS applies the same idea to the recipient side.
- **Verification:** arXiv abstract page read (abstract).
- **Also surfaced, NOT VERIFIED (titles from search results only, not opened):** arXiv 2612.08063 "TACT: Tracking Asking Cost over Time for Personalized Clarification in Human-Robot Interaction"; arXiv 2606.03135 "Uncertainty-Aware Clarification in LLM Agents with Information Gain"; arXiv 2611.05814 "Learning When Human Decisions Matter: Executor-Relative Consultation Value for LLM Agents". This is a crowded 2026 area and needs its own pass.

## 1.6 Do LLMs update like Bayesians from sparse evidence?

### 1.6a Falck, Wang & Holmes (2024) — negative
- **Title:** Is In-Context Learning in Large Language Models Bayesian? A Martingale Perspective
- **Authors:** Fabian Falck, Ziyu Wang, Chris Holmes
- **Venue/date:** ICML 2024; arXiv 2406.00793
- **URL:** https://arxiv.org/abs/2406.00793
- **Key claim:** Bayesian learning on exchangeable data implies a martingale property of predictive distributions. Three experiments find violations of it and deviations from Bayesian scaling of uncertainty with sample size, "falsifying the hypothesis that ICL is Bayesian".
- **Limitations:** synthetic exchangeable data; models of that date.
- **Relevance:** undermines any PRAXIS claim that the LLM's verbal updating is a posterior. Uncertainty reported after few observations should not be trusted to shrink at the right rate.
- **Verification:** arXiv abstract page read (abstract).

### 1.6b Gupta et al. (2025) — qualified positive
- **Title:** Enough Coin Flips Can Make LLMs Act Bayesian
- **Authors:** Ritwik Gupta, Rodolfo Corona, Jiaxin Ge, Eric Wang, Dan Klein, Trevor Darrell, David M. Chan
- **Venue/date:** ACL 2025 (main); arXiv 2503.04722
- **URL:** https://arxiv.org/abs/2503.04722
- **Key claim:** in biased-coin settings LLMs have miscalibrated priors (diverging zero-shot), in-context evidence outweighs explicit bias instructions, and updates broadly follow Bayesian posteriors, with deviations mostly from the prior rather than the update. "With sufficient demonstrations ... LLMs update their priors in a Bayesian manner."
- **Limitations:** the positive result needs "sufficient" demonstrations in a one-parameter toy. The few-observation regime is where the miscalibrated prior dominates.
- **Relevance:** for PRAXIS the prior is the whole game (very few observations). This paper says the prior is the weak part.
- **Verification:** arXiv abstract page read (abstract).

### 1.6c Qiu et al. (2025/2026) — negative, with a fix
- **Title:** Bayesian Teaching Enables Probabilistic Reasoning in Large Language Models
- **Authors:** Linlu Qiu, Fei Sha, Kelsey Allen, Yoon Kim, Tal Linzen, Sjoerd van Steenkiste
- **Venue/date:** Nature Communications (per arXiv comment; DOI 10.1038/s41467-025-67998-6, volume/issue not listed); arXiv 2503.17523 (v1 21 Mar 2025, v3 15 Jan 2026)
- **URL:** https://arxiv.org/abs/2503.17523
- **Key claim:** on multi-round user-preference inference, off-the-shelf LLMs fall well short of a normative Bayesian model in belief updating. Fine-tuning to mimic the Bayesian model's predictions substantially improves updating and transfers to new tasks.
- **Limitations:** the fix needs fine-tuning on a domain where the normative model can be computed.
- **Relevance:** the most on-point negative result for "updates from very few observations" in an interactive setting. Supports externalising the belief update (as in 1.5f) rather than trusting it.
- **Verification:** arXiv abstract page read (abstract).

### 1.6d Zhu & Griffiths (2024) — coherence
- **Title:** Incoherent Probability Judgments in Large Language Models
- **Authors:** Jian-Qiao Zhu, Thomas L. Griffiths
- **Venue/date:** arXiv 2401.16646 (30 Jan 2024); later proceedings version exists, venue NOT VERIFIED
- **URL:** https://arxiv.org/abs/2401.16646
- **Key claim:** LLM probability judgments violate probabilistic identities in systematic, human-like ways; patterns are closer to a Bayesian Sampler account.
- **Relevance:** numeric probabilities elicited for a situation model will not be coherent across related events; expected-utility arithmetic on them inherits that.
- **Verification:** search snippet (arXiv HTML summarised). Page not opened.

### 1.6e Krishnamurthy et al. (2024) — exploration
- **Title:** Can large language models explore in-context?
- **Authors:** Akshay Krishnamurthy, Keegan Harris, Dylan J. Foster, Cyril Zhang, Aleksandrs Slivkins
- **Venue/date:** NeurIPS 2024; arXiv 2403.15371
- **URL:** https://arxiv.org/abs/2403.15371
- **Key claim:** in multi-armed bandits with history in the prompt, only one configuration explored satisfactorily: GPT-4 with chain-of-thought and an externally summarised history (sufficient statistics). Others, including CoT on raw history, did not explore robustly.
- **Limitations:** GPT-3.5, GPT-4, Llama 2; simple bandits.
- **Relevance:** direct evidence that an external structured summary of evidence helped where free CoT did not. This is the best existing support for PRAXIS's explicit evidence ledger, with old models.
- **Verification:** arXiv abstract page read (abstract).
- **Gap:** I did not verify any 2025-2026 study testing these questions on current frontier reasoning models specifically. Whether the negative findings survive is NOT VERIFIED.

## 1.7 Structured scaffolds vs plain chain-of-thought; faithfulness

### 1.7a Wang et al. (2024) — budget-aware evaluation
- **Title:** Reasoning in Token Economies: Budget-Aware Evaluation of LLM Reasoning Strategies
- **Authors:** Junlin Wang, Siddhartha Jain, Dejiao Zhang, Baishakhi Ray, Varun Kumar, Ben Athiwaratkun
- **Venue/date:** arXiv 2406.06461 (10 Jun 2024); venue NOT VERIFIED on the page
- **URL:** https://arxiv.org/abs/2406.06461
- **Key claim:** when compute budget is accounted for, "complex reasoning strategies often don't surpass simpler baselines purely due to algorithmic ingenuity". Chain-of-thought with self-consistency at matched budget often beats published strategies. Multi-agent debate and Reflexion can get worse with more compute.
- **Relevance:** sets the fairness standard for PRAXIS baselines: every scaffold result needs a CoT + self-consistency baseline at equal total tokens (and equal number of model calls), otherwise the gain is uninterpretable.
- **Verification:** arXiv abstract page read (abstract).

### 1.7b Sprague et al. (2024/2025)
- **Title:** To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning
- **Authors:** Zayne Sprague, Fangcong Yin, Juan Diego Rodriguez, Dongwei Jiang, Manya Wadhwa, Prasann Singhal, Xinyu Zhao, Xi Ye, Kyle Mahowald, Greg Durrett
- **Venue/date:** ICLR 2025; arXiv 2409.12183
- **URL:** https://arxiv.org/abs/2409.12183
- **Key claim:** meta-analysis plus own experiments: CoT helps mainly on math and logic; much smaller gains elsewhere. On MMLU, CoT is about equal to direct answering unless the question or answer contains an equals sign.
- **Relevance:** social/pragmatic judgment is a non-symbolic domain, where even plain CoT adds little over direct answering. A PRAXIS gain cannot be assumed to come from "more reasoning"; a direct-answer baseline is needed too.
- **Verification:** arXiv abstract page read (abstract).

### 1.7c Meincke, Mollick, Mollick & Shapiro (2025)
- **Title:** Prompting Science Report 2: The Decreasing Value of Chain of Thought in Prompting
- **Authors:** Lennart Meincke, Ethan Mollick, Lilach Mollick, Dan Shapiro
- **Venue/date:** arXiv 2506.07142 (8 Jun 2025); technical report, not peer reviewed
- **URL:** https://arxiv.org/abs/2506.07142
- **Key claim:** for non-reasoning models CoT gives a small average gain with more variability; for models that reason by default, an explicit CoT request yields marginal, if any, accuracy gains while substantially increasing time and tokens.
- **Limitations:** report, no numbers in the abstract; concerns CoT prompts, not structured scaffolds.
- **Relevance:** prompt-level scaffolding has shrinking returns on reasoning models; PRAXIS must test on reasoning models with thinking enabled.
- **Verification:** arXiv abstract page read (abstract).

### 1.7d Tam et al. (2024)
- **Title:** Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models
- **Authors:** Zhi Rui Tam, Cheng-Kuang Wu, Yi-Lin Tsai, Chieh-Yen Lin, Hung-yi Lee, Yun-Nung Chen
- **Venue/date:** EMNLP 2024 Industry Track, pp. 1218-1236; arXiv 2408.02442
- **URL:** https://arxiv.org/abs/2408.02442
- **Key claim:** format restrictions (e.g. JSON mode) can reduce reasoning performance, with stricter constraints giving larger drops; reasoning in free text and converting afterwards preserves quality.
- **Relevance:** a rigid situation-model schema can itself cost accuracy. A fair PRAXIS design lets the model reason freely and then fill the schema, and the ablation should separate "schema content" from "schema format".
- **Verification:** search snippet (arXiv and ACL Anthology pages summarised). Page not opened.

### 1.7e Turpin et al. (2023)
- **Title:** Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting
- **Authors:** Miles Turpin, Julian Michael, Ethan Perez, Samuel R. Bowman
- **Venue/date:** NeurIPS 2023; arXiv 2305.04388
- **URL:** https://arxiv.org/abs/2305.04388
- **Key claim:** biasing features (e.g. reordering options so the answer is always "(A)") change answers, and the CoT explanation usually does not mention them. Accuracy drops by up to 36% on 13 BIG-Bench Hard tasks (GPT-3.5, Claude 1.0). "CoT explanations can systematically misrepresent the true reason for a model's prediction."
- **Relevance:** a written situation model may be a rationalisation of a decision reached otherwise. PRAXIS needs causal tests (edit the situation model, check that the action changes), not inspection.
- **Verification:** arXiv abstract page read (abstract).

### 1.7f Lanham et al. (2023)
- **Title:** Measuring Faithfulness in Chain-of-Thought Reasoning
- **Authors:** Tamera Lanham, Anna Chen, Ansh Radhakrishnan, Benoit Steiner, Carson Denison, Danny Hernandez, Dustin Li, Esin Durmus, Evan Hubinger, Jackson Kernion, Kamilė Lukošiūtė, Karina Nguyen, Newton Cheng, Nicholas Joseph, Nicholas Schiefer, Oliver Rausch, Robin Larson, Sam McCandlish, Sandipan Kundu, Saurav Kadavath, Shannon Yang, Thomas Henighan, Timothy Maxwell, Timothy Telleen-Lawton, Tristan Hume, Zac Hatfield-Dodds, Jared Kaplan, Jan Brauner, Samuel R. Bowman, Ethan Perez
- **Venue/date:** arXiv 2307.13702 (17 Jul 2023); preprint
- **URL:** https://arxiv.org/abs/2307.13702
- **Key claim:** interventions on the CoT (truncation, inserted mistakes, paraphrase) show that reliance on the stated reasoning varies widely by task; larger, more capable models are generally less faithful on most tasks studied.
- **Relevance:** supplies the intervention protocol PRAXIS should reuse on its situation model (corrupt one field, measure action change).
- **Verification:** arXiv abstract page read (abstract).

### 1.7g Chen et al. (2025)
- **Title:** Reasoning Models Don't Always Say What They Think
- **Authors:** Yanda Chen, Joe Benton, Ansh Radhakrishnan, Jonathan Uesato, Carson Denison, John Schulman, Arushi Somani, Peter Hase, Misha Wagner, Fabien Roger, Vlad Mikulik, Samuel R. Bowman, Jan Leike, Jared Kaplan, Ethan Perez
- **Venue/date:** arXiv 2505.05410 (8 May 2025); preprint
- **URL:** https://arxiv.org/abs/2505.05410
- **Key claim:** across six hint types, reasoning models that use a hint disclose it in their CoT in at least 1% of cases in most settings but often in fewer than 20%.
- **Relevance:** unfaithfulness persists in reasoning models. Same implication as 1.7e.
- **Verification:** arXiv abstract page read (abstract).

**Bottom line for 1.7:** I found no verified study showing an explicit structured scaffold beating plain CoT at matched tokens on frontier reasoning models for social or pragmatic tasks. The verified evidence points the other way in general (1.7a-d), with one positive data point for externalised state on older models (1.6e) and positive results for hybrid LLM + explicit Bayesian module designs (1.5f, 1.5h).

## 1.8 Signalling, attention, scripts

### 1.8a Spence (1973)
- **Title:** Job Market Signaling
- **Authors:** Michael Spence
- **Venue/date:** Quarterly Journal of Economics 87(3):355-374, August 1973
- **URL:** https://econpapers.repec.org/RePEc:oup:qjecon:v:87:y:1973:i:3:p:355-374.
- **Key claim (standard statement):** when employers cannot observe productivity, an action can be an informative signal only if its cost is negatively correlated with productivity (single-crossing), so that low types do not find it worthwhile to imitate. Signalling equilibria are multiple and can be socially wasteful.
- **Assumptions:** rational employers with self-confirming beliefs; cost differences across types.
- **Relevance:** gives PRAXIS a precise test for an action: is it cheap for everyone? A one-click application carries no signal because cost is zero for all types. This is a derivable prediction, and 2.9-2.11 below test it empirically.
- **Verification:** search snippet (bibliographic, section headings). Paper NOT read today.

### 1.8b Zahavi (1975); Grafen (1990) — costly signalling
- **Titles:** "Mate selection—a selection for a handicap" (Zahavi, Journal of Theoretical Biology 53:205-214, 1975); "Biological signals as handicaps" (Grafen, Journal of Theoretical Biology 144:517-546, 1990)
- **URL:** NOT VERIFIED (no publisher page opened); a critical review is at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7004190/
- **Key claim:** signals are reliable when they are differentially costly. Caveat found today: Penn & Számadó (2020 review, PMC7004190) argue that Grafen's model does not actually support the handicap hypothesis as Zahavi stated it; what matters is differential marginal cost, not waste.
- **Relevance:** background for "cost carries information". Cite Spence for the labour-market version; cite the biology only with the caveat.
- **Verification:** search snippet (bibliographic details from secondary sources). Zahavi's page range is from secondary citations.

### 1.8c Simon (1971)
- **Title:** Designing Organizations for an Information-Rich World
- **Authors:** Herbert A. Simon
- **Venue/date:** in Martin Greenberger (ed.), Computers, Communications, and the Public Interest, Johns Hopkins Press, 1971. Pages 37-52 per one bibliography (passage at pp. 40-41); page numbers NOT VERIFIED against the book.
- **URL:** NOT VERIFIED (no authoritative page opened)
- **Key claim:** information consumes the attention of its recipients, so "a wealth of information creates a poverty of attention"; the scarce resource to design around is recipient attention, and most of the cost of a message falls on the receiver.
- **Relevance:** the conceptual source of PRAXIS's "bottlenecks/attention limits" field. The recipient's attention budget, not the sender's effort, determines whether an action is processed.
- **Verification:** search snippet (quote and citation confirmed in several secondary sources). Chapter NOT read.

### 1.8d Schank & Abelson (1977)
- **Title:** Scripts, Plans, Goals and Understanding: An Inquiry into Human Knowledge Structures
- **Authors:** Roger C. Schank, Robert P. Abelson
- **Venue/date:** Lawrence Erlbaum Associates, Hillsdale NJ, 1977
- **URL:** NOT VERIFIED (a Routledge reissue listing exists: https://www.routledge.com/products/9780203781036, not opened)
- **Key claim:** a script is a stereotyped sequence of actions defining a well-known situation, with roles, props and entry conditions (the restaurant script); plans and goals handle what scripts do not cover.
- **Limitations noted in a secondary source found today:** scripts alone "lack intentionality" (1981 IJCAI paper on BORIS).
- **Relevance:** the "recipient-side workflow" in PRAXIS is a script for the institution (how an application is routed and processed). The known brittleness of scripts is why PRAXIS adds incentives and goals on top.
- **Verification:** search snippet (bibliographic; content from secondary sources). Book NOT read.

## 1.9 "Practical wisdom" / phronesis as an AI target

### 1.9a Johnson et al. (2024-2026)
- **Title:** Imagining and building wise machines: The centrality of AI metacognition
- **Authors:** Samuel G. B. Johnson, Amir-Hossein Karimi, Yoshua Bengio, Nick Chater, Tobias Gerstenberg, Kate Larson, Sydney Levine, Melanie Mitchell, Iyad Rahwan, Bernhard Schölkopf, Igor Grossmann
- **Venue/date:** arXiv 2411.02478 (v1 4 Nov 2024, v4 7 Jan 2026); journal venue NOT VERIFIED (none on the page)
- **URL:** https://arxiv.org/abs/2411.02478
- **Key claim:** capability has outpaced wisdom. Wisdom is a toolkit for problems too messy for formal analysis: object-level heuristics plus metacognitive strategies (intellectual humility, perspective-taking, context adaptability). Current AI is weakest at the metacognitive part. Discusses benchmarking, training and deployment of wise AI.
- **Limitations:** position paper; no operational benchmark.
- **Relevance:** "wise AI" is already a named, high-profile construct. PRAXIS's "pragmatic action intelligence" overlaps with it (perspective-taking, context adaptation) and must be positioned as a narrow operationalisation: judging the downstream consequences of an available action in an institutional setting.
- **Verification:** arXiv abstract page read (abstract).

### 1.9b Other phronesis-for-AI work surfaced (weakly verified)
- Quinn, Wind, Walker, Phoenix, Zhu & Han, "Exploring Artificial Phronesis: Prompt Framing and Moral Alignment in Large Language Models" (https://philarchive.org/rec/QUIEAP-3). Applies a Short Phronesis Measure to LLM responses; reports that responses simulate phronesis dimensions and shift with prompt framing. Venue and year NOT VERIFIED (page returned 403).
- "AI practical wisdom and compassion", AI and Ethics (Springer), 2025, https://link.springer.com/article/10.1007/s43681-025-00877-4. Authors NOT VERIFIED.
- Eisikovits & Feldman, "AI and Phronesis", Moral Philosophy and Politics, 2022 (DOI 10.1515/mopp-2021-0026). Argues AI erodes human practical judgment; about humans, not machine competence.
- **Verification:** search snippet only for all three.
- **Finding:** in this (single-search) pass, phronesis-for-AI work is almost entirely moral/virtue-ethics framed. I found no named construct matching "pragmatic action intelligence" in the sense of non-moral, institution-aware action selection, and no standard benchmark for it. This is absence of evidence from a thin search, not proof of novelty.

---

# PART 2 — Empirical grounding for a recruitment simulator

## 2.1 Burks, Cowgill, Hoffman & Housman (2015) — referrals, nine firms
- **Title:** The Value of Hiring through Employee Referrals
- **Authors:** Stephen V. Burks, Bo Cowgill, Mitchell Hoffman, Michael Housman
- **Venue/date:** Quarterly Journal of Economics 130(2):805-839, 2015. Working-paper version: IZA DP 7382 (May 2013), "The Value of Hiring through Referrals".
- **URL:** https://econpapers.repec.org/RePEc:oup:qjecon:v:130:y:2015:i:2:p:805-839 ; WP https://docs.iza.org/dp7382.pdf
- **Population/design:** observational personnel data from nine large firms in call centers, trucking and high-tech; applicant-level and worker-level records. Not an experiment.
- **Effects as read (2013 IZA working paper, Appendix Table C7, OLS of hired on referral status, applicant level):**
  - Call centers: referral coefficient +0.0706 (se 0.0013), N = 363,394; non-referred mean hire rate 0.0706. Referred applicants are hired at roughly twice the rate.
  - Trucking: +0.1186 (se 0.0019) on a non-referred mean of 0.171; N withheld.
  - High-tech: offer +0.0175, hired +0.0137, on non-referred means of 0.0039 and 0.0028; N = 1,175,016. Roughly a five- to six-fold hire rate from a very low base.
  - WP abstract: referred workers are "10-30% less likely to quit"; similar on common productivity metrics, better on rare high-impact ones (patents, truck accidents).
  - QJE abstract (via search): referred applicants are more likely to be hired and to accept offers despite similar skill characteristics; substantially less likely to quit; higher profits per worker in call centers and trucking from lower turnover and recruiting costs.
- **Caveats:** the numbers above come from the 2013 working paper; the published QJE tables were NOT read and may differ. Raw correlations: referred applicants are selected (who gets referred) and may apply to different openings. The hire-rate gap is not the causal effect of obtaining a referral for a given person. Nine firms, three industries, 2000s-2012 data.
- **Relevance:** calibrates the referral-vs-cold hire-rate multiplier and its strong dependence on base rate (2x at a 7% base, about 5x at a 0.3% base).
- **Verification:** full-text grep of the IZA WP PDF (Table C7 and data section read); QJE abstract via search snippet; IZA abstract page read.

## 2.2 Brown, Setren & Topa (2016) — one firm's referral system
- **Title:** Do Informal Referrals Lead to Better Matches? Evidence from a Firm's Employee Referral System
- **Authors:** Meta Brown, Elizabeth Setren, Giorgio Topa
- **Venue/date:** Journal of Labor Economics 34(1):161-209, 2016 (DOI 10.1086/682338). Working paper: FRB New York Staff Report 568 (Aug 2012, rev. June 2013).
- **URL:** https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr568.html
- **Population/design:** one US corporation with 2,000-5,000 employees; all hires 2000-April 2011 and all applicants 2006-2010; observational, with regressions controlling for posting characteristics. Estimation sample of 1,774 unique employees, 29% referred.
- **Effects as read (Staff Report 568, June 2013):**
  - Referred candidates are 6% of applicants but 21% of interviewees, 27% of offer recipients and 29% of hires. Job-board applicants are 60% of applicants, 40% of interviewees and 24% of offers and hires.
  - Relative to job-board applicants, referred applicants are 7.3 percentage points more likely to be interviewed and 2.4 points more likely to receive an offer; conditional on interview, 14.0 points more likely to receive an offer (all significant at 1%).
  - Baselines (footnote 27): 6.0% of job-board applicants are interviewed; 32.3% of job-board interviewees get offers. So referred applicants are "more than twice as likely" to be interviewed and about 40% more likely to get an offer conditional on interview.
  - Initial wage advantage that dissipates; longer tenure; effects stronger at lower skill levels (abstract).
- **Caveats:** a single firm; pre-2011; observational, so selection of who is referred is not separated from the effect of the referral. Numbers are from the working paper; the JOLE version was NOT read.
- **Relevance:** the best stage-by-stage funnel (application → interview → offer) by channel for a simulator. Most of the referral advantage is at the screening stage.
- **Verification:** full-text grep of the Staff Report PDF (abstract, data section, Prediction 1 results and footnote 27 read); journal details via search snippet.

## 2.3 Pallais & Sands (2016) — referral field experiments
- **Title:** Why the Referential Treatment? Evidence from Field Experiments on Referrals
- **Authors:** Amanda Pallais, Emily Glassberg Sands
- **Venue/date:** Journal of Political Economy 124(6):1793-1828, 2016 (DOI 10.1086/688850); NBER WP 21357 (July 2015)
- **URL:** https://ideas.repec.org/a/ucp/jpolec/doi10.1086-688850.html ; summary https://www.povertyactionlab.org/evaluation/effect-referrals-online-labor-market
- **Population/design:** three randomized experiments on oDesk (now Upwork) in 2013; workers in the Philippines; the researchers acted as employer, hired experienced workers, solicited their referrals, and hired referred and non-referred applicants. 1,266 referrers, referred and non-referred workers overall.
- **Effects as read (J-PAL summary page, not the paper):** referred workers were about 11 percentage points more likely to submit work on time and about 20 points more likely to continue the job; they outperformed even at a firm where they had not been referred (selection); they performed especially well when working with their own referrer (team production); referrer monitoring had no detectable effect.
- **Caveats:** all numbers are from a secondary summary by the research network, not from the paper (NBER and author PDFs returned 403). The experiments measure the performance of referred workers once hired; they do not estimate the effect of a referral on the probability of being hired by a real employer. Online micro-tasks, Philippines.
- **Relevance:** supports modelling the referral as real information about the candidate (selection), which is why rational employers weight it. Does not give a callback multiplier.
- **Verification:** search snippet for bibliographic details and abstract; J-PAL evaluation page read (abstract-level). Paper NOT read.

## 2.4 Bertrand & Mullainathan (2004) — classic correspondence study
- **Title:** Are Emily and Greg More Employable than Lakisha and Jamal? A Field Experiment on Labor Market Discrimination
- **Authors:** Marianne Bertrand, Sendhil Mullainathan
- **Venue/date:** American Economic Review 94(4):991-1013, 2004; NBER WP 9873
- **URL:** https://www.nber.org/papers/w9873
- **Population/design:** fictitious resumes sent to over 1,300 help-wanted newspaper ads in Boston and Chicago (sales, administrative support, clerical, customer service); N = 4,870 resumes; names randomized.
- **Effects as read:** White-sounding names 9.65% callback, African-American-sounding names 6.45%; "50 percent more callbacks". Higher resume quality raises callbacks more for White names.
- **Caveats:** 2001-02, newspaper ads, two cities, entry-level jobs; measures callbacks, not hires.
- **Relevance:** baseline cold-application callback rate in that era was under 10%, and resume quality has limited marginal effect. Both are useful simulator anchors, with the era caveat.
- **Verification:** full-text grep of a PDF copy of the AER article (abstract, design paragraph, callback figures and sample-size line read).

## 2.5 Kline, Rose & Walters (2022) — large employers
- **Title:** Systemic Discrimination Among Large U.S. Employers
- **Authors:** Patrick Kline, Evan K. Rose, Christopher R. Walters
- **Venue/date:** Quarterly Journal of Economics 137(4):1963-2036, 2022; NBER WP 29053
- **URL:** https://www.nber.org/papers/w29053
- **Population/design:** over 83,000 fictitious applications to entry-level jobs on the web portals of 108 Fortune 500 firms, up to 125 jobs per firm in distinct US counties, eight applications per job.
- **Effects as read (working-paper PDF):** 24% of applications were contacted within 30 days. Distinctively Black names reduce contact by 2.1 percentage points (9% of the Black mean). Between-firm standard deviation of the racial gap is 1.9 points; of the gender gap, 2.7 points.
- **Caveats:** entry-level jobs at very large firms; contact, not hire; the 24% contact rate is far higher than in 2.4, showing that base callback rates vary a lot by job type and era.
- **Relevance:** (i) base contact rate for cold online applications to entry-level corporate jobs; (ii) large, persistent between-firm heterogeneity in screening behaviour, which supports PRAXIS's premise that the recipient-side process is a latent variable worth inferring.
- **Verification:** full-text grep of the 2021 working-paper PDF (abstract and introduction passages read); publication details via search snippet.

## 2.6 Quillian, Pager, Hexel & Midtbøen (2017) — meta-analysis
- **Title:** Meta-analysis of field experiments shows no change in racial discrimination in hiring over time
- **Authors:** Lincoln Quillian, Devah Pager, Ole Hexel, Arnfinn H. Midtbøen
- **Venue/date:** PNAS 114(41):10870-10875, 2017 (DOI 10.1073/pnas.1706255114)
- **URL:** https://doi.org/10.1073/pnas.1706255114 (not opened)
- **Design/effect:** 28 US field experiments, 55,842 applications to 26,326 positions; no change in discrimination against African Americans since 1989; some decline for Latinos.
- **Relevance:** shows the correspondence-study method is mature and stable; it is the right template if PRAXIS ever validates the simulator against the field.
- **Verification:** search snippet only.

## 2.7 Davis & Samaniego de la Parra (2024) — application timing and volume
- **Title:** Application Flows
- **Authors:** Steven J. Davis, Brenda Samaniego de la Parra
- **Venue/date:** NBER WP 32320 (April 2024; a revision dated December 2025 is reported by search); IZA DP 16903
- **URL:** https://www.nber.org/papers/w32320 ; https://docs.iza.org/dp16903.pdf
- **Population/design:** descriptive; 125 million applications linked to 7.5 million postings and 57,000 employer-side clients on Dice.com (technical occupations), January 2012 to December 2017.
- **Effects as read (IZA DP PDF):** median posting duration 7 days, often only two or three; 45% of applications go to vacancies posted within the previous 48 hours and 60% within 96 hours; standard postings receive on average 2.1 applications on day one and 2.4 on day two; applications per posting are far too uneven for random search; recruitment and staffing firms account for two-thirds of postings. The authors argue the bunching favours a non-sequential employer strategy (collect a batch, then screen).
- **Caveats:** technical jobs on one board, 2012-2017; describes application flows only. It contains NO data on which applicants were reviewed, called back or hired, so it does not show that applying early raises success.
- **Relevance:** calibrates arrival process and posting lifetime in a simulator. It establishes a hard deadline effect (postings close in days) but not an order-of-review effect.
- **Verification:** full-text grep of the IZA DP PDF (abstract, Section III passages read).

## 2.8 Horton & Vasserman (2021); Horton, Vasserman & Watt — application caps and crowd-out
- **Title:** Job-Seekers Send Too Many Applications: Experimental Evidence and a Partial Solution (draft dated 5 Feb 2021); later version "Reducing congestion in labor markets: A case study in simple market design" (Horton, Vasserman, Watt)
- **Venue/date:** working paper; the later version is listed on the author's page as revise-and-resubmit at American Economic Journal: Microeconomics. Not yet published as far as verified.
- **URL:** https://john-joseph-horton.com/papers/reducing-congestion-in-labor-markets-a-case-study-in-simple-market-design/ ; PDF https://john-joseph-horton.com/papers/autopause.pdf
- **Population/design:** randomized field experiment in an online labor market (platform unnamed); 23,075 treated and 22,667 control job posts. Treated posts stopped accepting applicants at 50 applicants or 120 hours unless the employer clicked to opt out.
- **Effects as read (2021 PDF):** applicants per treated job fell by about 4, or 11% (20 fewer at the 95th percentile). No detectable change in fill rate (about 41% in both arms) or match quality. Only about 7% of employers opted out. About 10% of openings were affected by the cap, but those attracted 43% of applications. A worker applying to a treated job had a 17% higher probability of being hired. Treated employers were 33% less likely to hire an applicant who arrived after the 55th.
- **Caveats:** working paper (2021 text read; later revisions may change numbers). Online freelance platform, short gigs. The crowd-out result concerns late applicants to already-crowded posts; it is not a clean estimate of a position effect for an individual applicant.
- **Relevance:** the strongest causal evidence that marginal applications to crowded postings are mostly wasted and that late applicants in large pools are inframarginal. Directly supports the PRAXIS claim that "available" does not mean "sensible", and gives numbers for it.
- **Verification:** full-text grep of the 2021 PDF (abstract, introduction, Section 4.4 read); author's page read for current title/status.

## 2.9 Wiles, Munyikwa & Horton (2023/2025) — algorithmic resume assistance
- **Title:** Algorithmic Writing Assistance on Jobseekers' Resumes Increases Hires
- **Authors:** Emma Wiles (earlier versions: Emma van Inwegen), Zanele Munyikwa, John J. Horton
- **Venue/date:** Management Science 71(12):10144-10164, 2025 (DOI 10.1287/mnsc.2024.04528) per search; NBER WP 30886; arXiv 2301.08083 (19 Jan 2023)
- **URL:** https://arxiv.org/abs/2301.08083
- **Population/design:** randomized experiment with nearly half a million new jobseekers on an online labor market, 8 June to 14 July 2021; treatment was an algorithmic spelling/grammar writing service on the profile. This predates LLM tools.
- **Effects as read (arXiv v1 PDF):** treated jobseekers had an 8% higher probability of being hired (95% CI 3% to 13%), 7.8% more job offers, and 8.4% higher hourly wages. Treated workers did not send more applications. No evidence employers were less satisfied.
- **Caveats:** partial-equilibrium (about half treated); error-correction, not generative AI; online gig market; new entrants only. The paper explicitly interprets writing quality as helping employers ascertain ability rather than as a signal, which may not hold when everyone uses the tool.
- **Relevance:** clean evidence that presentation quality has a causal, moderate effect on hiring. Also shows the gain is within-application quality, not volume.
- **Verification:** arXiv abstract page read; full-text grep of the arXiv v1 PDF (abstract, introduction results, design paragraph). Published version NOT read.

## 2.10 Cui, Dias & Ye (2025/2026) — generative AI cover letters
- **Title:** Signaling in the Age of AI: Evidence from Cover Letters
- **Authors:** Jingyi Cui, Gabriel Dias, Justin Ye
- **Venue/date:** arXiv 2509.25054 (v1 29 Sep 2025, v3 10 Nov 2026); working paper. The v3 text thanks "our editor and referees", so it is under journal review; venue NOT VERIFIED.
- **URL:** https://arxiv.org/abs/2509.25054
- **Population/design:** Freelancer.com; rollout of the platform's "AI Bid Writer" on 19 April 2023 to workers on certain membership plans; difference-in-differences on access, IV for usage; application-level usage observed.
- **Effects as read (v3 PDF):** 64.6% of eligible workers used the tool at least once; 16.8% of all bids were AI-assisted. Access raised cover-letter tailoring by 0.16 SD (usage: 1.31 SD). Access raised callback probability by 5.2%, "significant at the 5% level but not at the 1% level and is not robust". The correlation between tailoring and callbacks fell by 51.8% after launch (abstract: 52%; v1 abstract: 51%), for both AI and non-AI letters, more so for experienced employers. The correlation between callbacks and platform reputation score rose by 22%. One SD more time editing an AI draft is associated with a 0.29 point higher offer probability (about 66% of the mean offer rate for AI-assisted applications). Reported callback rates are around 7-9%.
- **Caveats:** not randomized (access by membership plan); one platform; the "fell by 52%" result is a before/after change in a correlation; headline numbers changed slightly across versions.
- **Relevance:** the most direct 2023-2026 evidence that when a signal becomes cheap, employers discount it and shift weight to harder-to-fake signals (history, reputation). This is the recipient-side adaptation PRAXIS wants its agent to anticipate.
- **Verification:** arXiv abstract page read; full-text grep of the v3 PDF (abstract and introduction results read).

## 2.11 Galdin & Silbert (2025) — LLMs and written applications as signals
- **Title:** Making Talk Cheap: Generative AI and Labor Market Signaling
- **Authors:** Anais Galdin, Jesse Silbert
- **Venue/date:** arXiv 2511.08785 (11 Nov 2025); working paper
- **URL:** https://arxiv.org/abs/2511.08785
- **Population/design:** Freelancer.com data; LLM-based measure of how customised a proposal is to the posting; pre/post-LLM comparison plus an estimated structural signalling model and counterfactual.
- **Effects as read:** before LLMs employers had a high willingness to pay for workers with more customised applications; after, they did not. In the model counterfactual where written applications carry no signal, top-ability-quintile workers are hired 19% less often and bottom-quintile workers 14% more often.
- **Caveats:** the 19%/14% figures are structural-model counterfactuals, not observed changes; one platform; working paper.
- **Relevance:** quantifies the equilibrium cost of cheap applications (Spence's condition failing). Supports "tailoring no longer buys attention on its own".
- **Verification:** arXiv abstract page read; full-text grep of the PDF confirmed the 19%/14% lines.

## 2.12 Wiles & Horton (2025) — AI-written job posts (employer side)
- **Title:** Generative AI and labor market matching efficiency (earlier draft title per search: "More, but Worse: The Impact of AI Writing Assistance on the Supply and Quality of Job Posts")
- **Authors:** Emma Wiles, John J. Horton
- **Venue/date:** working paper; author's page lists revise-and-resubmit at Management Science
- **URL:** https://john-joseph-horton.com/papers/generative-ai-and-labor-market-matching-efficiency/
- **Design/effects as read (author's page abstract):** large field experiment on an online labor market; employers randomly offered AI-written first drafts were 19% more likely to post a job and spent 44% less time writing; matches did not increase; the extra posts came from employers with lower hiring intent and were more generic; welfare loss per post estimated at six times the employers' time savings.
- **Caveats:** working paper; one platform; welfare number is model-based.
- **Relevance:** a posting's existence is now a weaker signal of real hiring intent. The simulator should include low-intent postings.
- **Verification:** author's page read (abstract). Paper NOT read.

## 2.13 Gee (2019) — showing applicant counts
- **Title:** The More You Know: Information Effects on Job Application Rates in a Large Field Experiment
- **Authors:** Laura K. Gee
- **Venue/date:** Management Science (DOI 10.1287/mnsc.2017.2994), year as indexed NOT VERIFIED (2019 commonly cited); IZA DP 10372
- **URL:** https://pubsonline.informs.org/doi/10.1287/mnsc.2017.2994
- **Design/effect:** 2.3 million LinkedIn job seekers randomized to see or not see the number of applicants on a posting; seeing it raised the likelihood of finishing an application by 3.5% (IZA version).
- **Caveats:** outcome is applying, not hiring.
- **Relevance:** seekers do not shy away from visibly crowded postings; if anything the reverse. Useful for modelling competitor behaviour.
- **Verification:** search snippet only.

## 2.14 Hong, Peng, Burtch & Huang (2021) — direct messaging employers
- **Title:** Just DM Me (Politely): Direct Messaging, Politeness, and Hiring Outcomes in Online Labor Markets
- **Authors:** Yili Hong, Jing Peng, Gordon Burtch, Ni Huang
- **Venue/date:** Information Systems Research 32(3):786-800, 2021 (DOI 10.1287/isre.2021.1003)
- **URL:** https://pubsonline.informs.org/doi/10.1287/isre.2021.1003
- **Design/effect (from search summary of the abstract):** more than 470,000 job applications on an online labor market; directly messaging a prospective employer is associated with about an 8.9% higher probability of being hired; larger for disadvantaged workers (low tenure, poor fit); the benefit shrinks as more applicants message the same employer; depends on politeness; typos weaken it.
- **Caveats:** observational (identification strategy NOT VERIFIED); messaging happens inside a platform, to an employer who has already posted and to whom the worker has applied. It is not cold outreach to a recruiter. Whether 8.9% is relative or absolute is NOT VERIFIED.
- **Relevance:** the closest primary evidence to "contact the decision-maker directly", including a congestion effect (benefit falls as others do it).
- **Verification:** search snippet only; also cited and described in the Wiles et al. PDF I read.

## 2.15 Milkman, Akinola & Chugh (2015) — cold emails (academia, not hiring)
- **Title:** What Happens Before? A Field Experiment Exploring How Pay and Representation Differentially Shape Bias on the Pathway into Organizations
- **Authors:** Katherine L. Milkman, Modupe Akinola, Dolly Chugh
- **Venue/date:** Journal of Applied Psychology, 2015 (volume/pages NOT VERIFIED)
- **URL:** https://papers.ssrn.com/abstract=2063742
- **Design/effect:** audit study; emails from fictitious prospective doctoral students to 6,548 professors asking for a meeting; 67% of emails received a response within a week; response differed by sender race/gender, most in business disciplines.
- **Caveats:** academia, student-to-professor, a low-cost request. It is not job seeking and does not transfer to recruiters.
- **Relevance:** only a proof that cold-outreach response can be studied by audit and that response rates to a short, appropriate request can be high in some institutions.
- **Verification:** search snippet only.

## 2.16 Rajkumar et al. (2022) — weak ties and job mobility
- **Title:** A causal test of the strength of weak ties
- **Authors:** Karthik Rajkumar, Guillaume Saint-Jacques, Iavor Bojinov, Erik Brynjolfsson, Sinan Aral
- **Venue/date:** Science 377(6612):1304-1310, 16 September 2022
- **URL:** https://pubmed.ncbi.nlm.nih.gov/36107999/
- **Design/effect:** randomized variation in LinkedIn's "People You May Know" recommendations for over 20 million people over five years (2 billion new ties, 600,000 new jobs). Moderately weak ties increased job mobility the most (inverted U); weak ties helped more in more digital industries.
- **Caveats:** the treatment is tie formation via recommendations, not outreach messages; the outcome is job transmission through a tie.
- **Relevance:** experimental support that building moderately weak ties changes job outcomes. It is the nearest causal evidence for the networking channel, but it does not price an individual cold message.
- **Verification:** search snippet only (PubMed abstract summarised).

## 2.17 Jabarian & Henkel (2025) — AI voice interviews (employer-side screening)
- **Title:** Voice AI in Firms: A Natural Field Experiment on Automated Job Interviews
- **Authors:** Brian Jabarian, Luca Henkel
- **Venue/date:** working paper, 2025 (SSRN/arXiv; arXiv identifier NOT VERIFIED)
- **URL:** https://business.columbia.edu/sites/default/files-efs/imce-uploads/ai/images/Jabarian_Voice%20AI%20in%20Firms.pdf (not opened)
- **Design/effect (search summary):** about 70,000 applicants randomized to human or AI voice interviewer; human recruiters made the decisions; offer rate 8.70% (human) vs 9.73% (AI), about 12% higher; higher job-start and one-month retention.
- **Caveats:** not peer reviewed; one recruitment firm and job type (details NOT VERIFIED); secondary sources disagree on retention figures.
- **Relevance:** evidence that the screening workflow itself is changing; low priority for the simulator.
- **Verification:** search snippet only.

---

## Where there is NO good evidence (as far as this audit found)

1. **Cold outreach to recruiters or hiring managers.** No peer-reviewed or working-paper study measuring the effect of a job seeker's cold email or LinkedIn message to a recruiter on interview or hire. The searches returned only vendor blogs and self-reported surveys, which are excluded. Nearest primary evidence: 2.14 (in-platform messaging, observational), 2.15 (academia), 2.16 (tie formation). Any simulator parameter for cold outreach would be an assumption.
2. **Causal effect of applying early / applicant position in the queue on being reviewed.** No primary study isolates this. Davis & Samaniego de la Parra show that applications bunch early and postings close fast; Horton & Vasserman show late applicants in crowded pools are less likely to be hired when a cap is imposed. The widely repeated "apply in the first 96 hours" odds figure traces to a 2017 vendor analysis and is NOT VERIFIED and excluded.
3. **Referral effect for the same person.** All referral hire-rate gaps found (2.1, 2.2) are observational comparisons of different people. No experiment randomizes whether a given real application carries a referral at a real employer.
4. **Low-friction "Easy Apply" style applications specifically.** No primary study found comparing one-click and full-form applications on callback. Evidence is indirect: congestion (2.8), cheap signals being discounted (2.10, 2.11).
5. **AI-assisted mass applying on conventional job boards / corporate ATS.** All verified 2023-2026 causal evidence is from online freelance platforms (Freelancer.com, an unnamed gig platform). A "45 percent year-over-year increase" in LinkedIn applications appears only as a media-sourced footnote inside Cui et al.; the primary source is NOT VERIFIED. A claim that the share of hires from online applications fell from 72% to 59% surfaced only via a newsletter summary of an unidentified working paper: NOT VERIFIED, do not use.
6. **Official statistics.** No official statistical series on applications per vacancy or callback rates by channel was located in this pass.
7. **Scaffold vs CoT on social tasks.** No verified matched-budget comparison of structured scaffolds vs plain reasoning for frontier reasoning models on pragmatic/social decision tasks.

## Access failures

- nber.org pages and PDFs returned HTTP 403 (w30886, w29053, w21357, w32320, w9873); author-hosted or IZA/arXiv copies were used where available.
- Pallais & Sands full text could not be retrieved from any host.
- philarchive.org returned 403.
- The arXiv MCP server failed to connect; arXiv pages were read via ordinary web fetch.
