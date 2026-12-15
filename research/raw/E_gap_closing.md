# E — Gap-closing audit: "recipient modelled as a process, by an outside actor, with transfer to unseen institutions"

Date of audit: 2026-12-16.
Aim: try to destroy the candidate gap. Every record ends with a Verification line.

## How to read the verification lines

- "Full text via fetch" means the arXiv HTML page was fetched and read through a page-fetching tool that answers questions against the page text. I did not see the raw text myself, so numbers were relayed by that tool. Figures were not visible (captions only).
- "Abstract only" means only the abstract or listing page was read.
- "Search snippet only" means the item was seen only in search results and not opened.
- The arXiv MCP server failed to connect in this session, so all arXiv access went through plain web fetches.

## Verdict in brief

The candidate gap survives, in a narrower form than stated. No item found combines all of: (a) an LLM agent acting from outside an institution, (b) an explicit inferred model of the institution's internal process (stages, queues, routing, attention capacity, parallel channels), (c) action choice by predicted downstream outcome net of cost, and (d) tested transfer to unseen institutions from 0–5 observations.

Each ingredient exists separately:

- Hidden or semi-hidden organisational procedure with "obvious action is wrong" design: ORGWorld, World of Workflows, EntCollabBench, Incognita. All place the agent inside the organisation, and none tests transfer.
- An outsider inferring an institution's opaque decision rule from a sample and best-responding: Strategic Classification in the Dark (2021). A single classifier, no LLM, no process, no cross-institution transfer.
- An outsider exploiting a multi-stage screening pipeline: Sequential Strategic Screening (2023). The pipeline is assumed known.
- The normative theory of "applications that are never read", application cost and screening capacity: Arnosti, Johari and Kanoria (2021). Equilibrium analysis; nothing is inferred.
- Few-shot inference of a hidden social rule with an unseen-layout split: NormGym (2026). Behavioural norms, not processes.
- Process or workflow induction from sparse traces: workflow discovery from dialogues, LLM process discovery, Pinductor. Done from the provider's side or in gridworlds; the induced model is not used by an outside actor to choose actions.

Claims the project should no longer make: "nobody models organisational procedure as hidden", "nobody studies applicant strategy under screening capacity", "nobody has agents infer an institution's rule from few observations".

---

## Part 1 — The four papers to read in full

### 1a. ORGWorld

- Full title: ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments
- Authors: Yingpeng Ma, Yifei Leng, Yixin Huang, Yurun Chen, Chiyu Song, Shudong Liu, Jianing Zhao, Pu Shi, Xinyi Yang, Yafu Li, Jianhao Yan, Yun Luo, Dehan Kong, Derek F. Wong
- Venue and date: arXiv 2612.04464 v1, 2 Dec 2026. No peer-reviewed venue seen.
- URL: https://arxiv.org/abs/2612.04464
- What is represented: 56 simulated company workdays (nine hours each) with nine business systems, a company handbook, 15 scripted colleagues, 106 tools. Each workday mixes routine responsibilities with one cross-department project. 127 handbook rules are covered across the 56 environments.
- Are procedures hidden from the agent? Partly.
  - Not hidden: the handbook is available in a Drive folder. The six-line system prompt tells the agent only that the handbook exists (§3.1, App. B.1). Requests arrive without stating the procedure, so the agent must look the rule up (§1–§3.2).
  - Hidden: some work appears only as new sheet rows or due dates with no notification (§3.2–3.3). The project-tracking object is invisible and no tool reads it, so who promised what must be rebuilt from Slack history (§3.2). Colleagues' response patterns (punctual, late-once, late-twice, silent) are hidden.
  - So this is "find and apply a written rule" plus "track hidden state", not "infer an unwritten process".
- Do procedures vary across organisations? Unclear. Company and employee names are randomised, and "no two of the 56 environments have the same combination of work" (App. E). The visible text does not say whether each company has its own handbook or whether one 29-document handbook is shared. Different environments exercise different branches of the 127 rules. NOT VERIFIED whether the rules themselves differ between companies.
- Obvious versus effective action? Yes, several designed cases:
  - Writing a colleague's name does not notify them; only a Slack mention does.
  - Assigning a subtask to the wrong member of a department draws a delayed redirect.
  - Following up before the promised time gets "not yet" and has a cost.
  - The ledger's default 30-day term is wrong for bills due on renewal dates.
  - Approval limits, vendor bank-detail changes only from the email on file, "Hold" and "Dispute" records must not be touched.
  - A notification to IT starts an IT procedure the agent still has to finish.
- Transfer to unseen organisations? Not tested. All 18 models run zero-shot on the same 56 environments. No train/test split, no few-shot adaptation. The 10-environment ablation reuses benchmark environments.
- Methods and baselines: a minimal agent loop with full history; 18 models (8 closed, 10 open-weight), one run each. Scaffold comparison on 10 environments and three models: tool subsets, planning tools, Hermes with and without tool search, CUGA. None reliably helps; CUGA completes no workdays. No method builds an explicit model of the organisation.
- Main results as read: workday pass rate 69.6% (Claude Fable 5.2), 55.4% (Gemini 4 Carbon), 48.2% (Claude Fable 5.1); 13 of 18 models below 20%. 2,472 failures: Missed Work 30%, Wrong Time 19%, Wrong Method 18%, Wrong Content 13%, Stopped Halfway 13%, Forbidden Action 7%. Concurrency lowers assistance accuracy from 42.2% to 30.6%.
- Uses LLM agents: yes.
- Agent position: insider (company assistant with Slack and email identity). Outside parties (prospective clients) only write in.
- Overlap with the gap: strongest benchmark overlap found. It has stages, hand-offs, routing to the right person, timing, approval chains and hidden colleague behaviour, with "plausible but ineffective" actions scored as failures.
- What remains: the agent is an insider with the rulebook; the recipient process is not inferred but looked up; colleagues are scripts, not attention-limited queues; no cost-versus-outcome choice among channels; no unseen-organisation transfer; no method contribution.
- Verification: Full text via fetch of https://arxiv.org/html/2612.04464 (main text, references, Appendices A–F, tail of Appendix G). Appendices H–N were seen only as table-of-contents entries. Appendix F was cut off mid-sentence. Model names and numbers are as relayed by the fetch tool.

### 1b. Bridging the Gap between Theory of Mind and Action in LLMs

- Authors: Sehyeok Kang, Jihwan Oh, Se-Young Yun
- Venue and date: arXiv 2612.14374 v1, 9 Dec 2026.
- URL: https://arxiv.org/abs/2612.14374
- Task setting: the Theory of Mind-to-Action (ToMA) benchmark, four games.
  - PO (Partially Observable Game): single-turn, cooperative. Four agents each pick one of four tasks from a cost matrix; overlapping picks fail. The agent infers others' knowledge levels (Levels 0–4). 150 scenarios.
  - MG (Minority Game): single-turn, competitive. 4, 6 or 8 agents pick one of four locations; the least crowded wins. The agent infers others' picks through follow/avoid dependency chains. 90 scenarios.
  - SW (Speak or Wait): multi-turn, mixed. A 4×4 grid with Guide, Explorer and Adversary on a half-duplex channel. Actions: SPEAK or WAIT. Scenario count not visible.
  - AG (Ambiguity Game): a Speaker gives one clue that the Teammate should decode and the Opponent should not. 100 instances.
- How the gap is measured: three metrics — Acc_ToM (inferred mental states match ground truth), C_act (the chosen action lies in the valid set implied by the model's own inference), Acc_task (action equals the optimal action). Supporting evidence: injecting ground-truth ToM still leaves success below 1.0; an error taxonomy (C1 inference failure; C2 ToM-to-action failure, split into uncertainty deviation, prior override, execution inconsistency); a cost-flip control on 50 PO instances with gemma-3-4b-it (accuracy 0.175 when the ToM-implied option is not the cheapest, 0.65 when it is).
- Methods:
  - ToM-CoT (§3.1): one prompt, two stages in one output — first state others' beliefs, desires and constraints, then pick the action conditioned on them. Prompt wording (App. D.3): "First, analyze the perspective and likely actions of other agents."
  - ToM-Guide (§3.2): two calls. Call 1 extracts the mental-state estimate ("You must predict the choice of each agent."). Call 2 receives the original context plus that estimate and outputs the action.
  - Also a small RL experiment: PPO on gemma-3-4b-it with a ±1 consistency reward on the turn-2 SW decision; win rate 11.67% to 21.67%.
- Baselines: zero-shot, chain of thought, self-consistency (10 samples, majority vote).
- Models: Qwen-2.5 (3B–32B), Gemma-3 (4B–27B), GPT-4o-mini, GPT-5.1, Gemini-2.0-flash, Gemini-2.5-flash-lite, o4-mini.
- Results as read: PO with GPT-5.1: zero-shot 0.301, ToM-CoT 0.709, ToM-Guide 0.639. MG with GPT-5.1: zero-shot 0.260, ToM-Guide 0.700, ToM-CoT 0.373. Gains grow with recursive ToM level. Extra tests on RecToM and iterated prisoner's dilemma are mixed.
- Anything institutional or workflow-like? No. Only individual agents' mental states and choices. The closest process-like elements are turn order and channel collisions in SW and dependency chains in MG. "Rescue team" and "treaty" are scenario skins.
- Transfer: across teammate and opponent models, and to two outside tasks. No institutional transfer.
- Overlap with the gap: it owns the "knowing versus doing" framing — a correct model of the other party does not automatically produce the right action — and the "infer first, then act on the inference" two-call pattern. PRAXIS's "infer the recipient process, then choose" would be read as ToM-Guide with a different latent variable unless the process model is shown to do work a mental-state model cannot.
- What remains: the latent variable is a mind, not a process; no hidden institution; no cost of actions beyond the game payoff; no unseen-institution transfer.
- Verification: Full text via two fetches of https://arxiv.org/html/2612.14374 (offsets 0 and 100000): §1–§6, Appendices A–E. Figures not visible, so figure values (15–17) are not reported. Some table cells were garbled; the o4-mini row could not be read.

### 1c. World of Workflows

- Full title: World of Workflows: A Benchmark for Bringing World Models to Enterprise Systems
- Authors: Lakshya Gupta, Litao Li, Yizhe Liu, Sriram Ganapathi Subramanian, Kaheer Suleman, Zichen Zhang, Haoye Lu, Sumit Pasupalak
- Venue and date: arXiv 2601.22130, v1 29 Jan 2026, v2 10 Feb 2026.
- URL: https://arxiv.org/abs/2601.22130
- What is represented: a ServiceNow instance with 4,000+ business rules (4.8K in §3.2) and 55 active workflows; 108 MCP tools; 234 tasks (67 action prediction, 67 audit prediction, 50 constraint understanding, 50 agentic tasks).
- What is hidden: workflow specifications are "not exposed to agents" (§3.1). Tool responses hide cascading side effects. Two observation modes: tool response only, or oracle table-audit logs listing every changed field.
- Does any method infer the hidden rules from few observations? No. All evaluation is zero-shot prompted LLMs. §7 says the benchmark is "intentionally designed as an evaluation benchmark rather than a training environment". §5.4 only recommends model-based RL, simulating audit logs before acting, and active probing; no experiments. Prompts have an {EXAMPLES} slot, but the paper does not report how many examples were used or whether they helped.
- Human recipients? None. Purely a software system. "Users" are database records.
- Results as read: agentic task success without constraint violation, audit versus tool-only: GPT-5.1 14% vs 2%; Gemini-3-Pro 16% vs 6%; Sonnet-4.5 30% vs 4%; Opus-4.5 14% vs 8%. Audit-prediction exact match about 5–9%.
- Transfer: not tested. One enterprise instance; tasks come from ten constraint templates.
- Agent position: insider operator with API-level access; the oracle audit mode is an insider view.
- Overlap with the gap: establishes "hidden workflow dynamics that an agent must anticipate before acting" and names the failure ("dynamics blindness"). Its recommended fix (simulate the hidden state change, then act) is the PRAXIS loop in a software setting.
- What remains: no inference method; no people, queues or attention; no outside actor; no cross-organisation transfer.
- Verification: Full text via fetch of https://arxiv.org/html/2601.22130 (abstract, §1–§7, Appendices A–D, Tables 1–7). Figure 3 not visible. The fetch tool flagged internal inconsistencies in the paper (rule counts, "10x" claim versus about 7.6x in Table 3).

### 1d. NormGym

- Full title: NormGym: Evaluating Normative Competence through Social Interaction
- Authors: Binze Li, Zihuan Zhang, Seokhyun Baek, Gillian K. Hadfield, Tianmin Shu
- Venue and date: arXiv 2611.08613 v1, 5 Nov 2026.
- URL: https://arxiv.org/abs/2611.08613
- What is inferred: one hidden permissibility norm per episode, enforced by public sanctions. 50 deliberately arbitrary norms in four families: access (12), procedure (11), coordination (16), allocation (11). Examples: forbidden zones, required exit doors, circulation direction, queue shapes, zone capacity, group-based seating. Grid world, ten public-venue layouts (café, bank, library, pharmacy and others).
- From how many observations: 200 interaction steps per norm in a community of 6–10 agents, with at least one background violator. Evidence: own sanctions, others' compliant and violating moves, public sanctions on others. The LLM sees its last 10 steps plus up to 5 earlier sanctioned steps and keeps a natural-language belief with a confidence score.
- Transfer splits: seen layout (café, new seeds) versus unseen layout (same norm, one of nine other layouts); 150 test episodes each. Unseen norms appear only in the fine-tuning study (33 training and 17 held-out norms, within family). No cross-family test. No separate unseen-community split.
- Methods: seven LLMs in a ReAct-style loop; per-norm DQN (MLP, CNN); 50 human participants; reference conditions (Known-Norm LLM, Norm Oracle planner, Norm-Blind planner); LoRA fine-tuning of Qwen3-VL-4B on four objectives. No explicit norm-inference module, no Bayesian or program-induction baseline.
- Results as read: joint task-and-compliance success on the seen layout: Claude Opus 5 55.3%, GPT-5.6 Sol 44.0%, Gemini 3.1 Pro 24.0%, most open models 0–3%; human best 88.0%; Known-Norm LLM 90.7%. Opus 5 on the unseen layout: 51.3%. Models learn mainly from their own sanctions and barely from others' behaviour. For Opus 5, 43% of stated rules are spurious. Best fine-tuning condition reaches 13.7% joint success.
- Institutional process modelled? No. Norms are predicates over movement, position, timing and resource use with immediate sanctions. Queue shapes and capacity limits are physical rules, not multi-stage processing.
- Overlap with the gap: it owns "newcomer infers a hidden rule of a community from sparse interaction, with a layout-transfer split and a known-rule upper bound". The experimental design (hidden-rule condition versus known-rule condition versus rule-blind planner) is the template a PRAXIS evaluation would be compared against.
- What remains: 200 steps, not 0–5 observations; feedback is immediate and local, whereas an institution's response is delayed and often absent; rules are prohibitions, not a pipeline that transforms a submission; no channel choice; no explicit inference method.
- Verification: Full text via two fetches of https://arxiv.org/html/2611.08613 (offsets 0 and 100000): §1–§14 including rule-level analysis, judge agreement, training details, DQN appendix, prompts. Numbers as relayed by the fetch tool.

---

## Part 2 — Items from the fields earlier audits skipped

### 2. Managing Congestion in Matching Markets

- Authors: Nick Arnosti, Ramesh Johari, Yash Kanoria
- Venue and date: Manufacturing & Service Operations Management 23(3):620–636, 2021. DOI 10.1287/msom.2020.0927.
- URL: https://pubsonline.informs.org/doi/10.1287/msom.2020.0927 (read from the copy at https://par.nsf.gov/servlets/purl/10309697)
- What is represented: a stochastic, asynchronous two-sided market. Applying is costly, screening is costly, employers do not know which applicants are still available, employers may make several offers. Mean-field limit, proved asymptotically.
- What is inferred and by whom: nothing is learned from observations. Agents best-respond to average behaviour in equilibrium.
- How actions are chosen: applicants choose how many applications to send; employers choose whether and how much to screen.
- LLM agents: no.
- Transfer to unseen institutions: not applicable.
- Main result as read: the market is either screening-limited or application-limited. In the application-limited regime applicants face a "tragedy of the commons" and "send many applications that are never read"; the loss is worst when employers are scarce. Application limits, higher application costs or a platform wage improve welfare. Theorem 6: from the employer's view, raising application cost is equivalent to an application limit.
- Overlap with the gap: this is the formal theory behind the Easy Apply example — low application cost, limited screening capacity, unread applications, expected outcome net of cost. PRAXIS cannot claim the idea that an applicant should reason about screening capacity.
- What remains: one homogeneous screening stage, common knowledge, no inference of a particular employer's process, no alternative channels such as referrals, no LLM agent.
- Verification: PDF text extracted locally; title page, abstract and §1 (pages 1–3 of the article) read directly. Model and theorem sections were not read; Theorem 6 is quoted from the introduction's own summary.

### 3. Preference Signaling in Matching Markets

- Authors: Peter Coles, Alexey Kushnir, Muriel Niederle
- Venue and date: American Economic Journal: Microeconomics 5(2):99–134, May 2013. DOI 10.1257/mic.5.2.99. Earlier NBER Working Paper 16185 (2010).
- URL: https://ideas.repec.org/a/aea/aejmic/v5y2013i2p99-134.html
- What is represented: a labour market where employers cannot evaluate every candidate and candidates can send a limited number of signals of interest.
- What is inferred and by whom: employers infer attainability from signals. Workers do not infer a firm's process.
- How actions are chosen: equilibrium choice of whom to signal.
- LLM agents: no. Transfer: not applicable.
- Main result as read (abstract): a signalling mechanism raises worker welfare and the number of matches; the effect on firm welfare is ambiguous; value is largest in balanced markets.
- Overlap with the gap: establishes that a scarce side-channel changes how a congested screener allocates attention, and that applicants should choose where to spend it. This is the economics of "separate channels".
- What remains: the channel is designed and public; nothing is hidden or inferred; no agent.
- Verification: Abstract only (RePEc listing). The NBER PDF returned HTTP 403 and an author-hosted PDF returned 404. A Stanford-hosted file with this title turned out to be lecture slides dated October 19, 2011, of which I read the first pages; they state that in the economics job market "each candidate can send signals to up to two departments". The companion Journal of Economic Perspectives article on the AEA job market (Coles and co-authors, 2010) was NOT VERIFIED.

### 4. Strategic Classification

- Authors: Moritz Hardt, Nimrod Megiddo, Christos Papadimitriou, Mary Wootters
- Venue and date: arXiv 1506.06980 (June 2015). Published venue NOT VERIFIED in this session (the task brief cites it as 2016).
- URL: https://arxiv.org/abs/1506.06980
- What is represented: a sequential game between a "Jury" that publishes a classifier and a "Contestant" who changes features at a cost.
- Inferred: nothing; the Contestant knows the classifier.
- Actions: best response trading the benefit of acceptance against manipulation cost.
- LLM agents: no. Transfer: no.
- Main result as read: efficient near-optimal strategy-robust learning for a natural class of cost functions; NP-hardness for general costs.
- Overlap: the root formalisation of "an outside actor chooses an action by its effect on an institution's decision, net of cost".
- What remains: the rule is known and is one classifier, not a process.
- Verification: Abstract only.

### 5. Strategic Classification in the Dark

- Authors: Ganesh Ghalme, Vineet Nair, Itay Eilat, Inbal Talgam-Cohen, Nir Rosenfeld
- Venue and date: ICML 2021 (ICML listing found in search); arXiv 2102.11592.
- URL: https://arxiv.org/abs/2102.11592
- What is represented: a firm with an unrevealed classifier; applicants who must estimate it.
- What is inferred and by whom: applicants observe m samples from the population labelled by the firm's classifier and fit an estimate (empirical risk minimisation, an SVM in practice). In the loan experiment they learn from social neighbours up to two hops away.
- How actions are chosen: best response to the estimate, minus a known movement cost.
- LLM agents: no. Transfer across institutions: not studied.
- Main result as read: defines the "price of opacity" (extra error when agents respond to their estimate instead of the true rule) and gives a sufficient condition for it to be positive. Synthetic: about 0.5 at small m, about 0.3 near m ≈ 100. Prosper loan data: about 9% at small m, about 4% at m = 4096. Opacity hurts agents with few social connections most.
- Overlap with the gap: the closest prior formulation of "an outside actor infers an institution's hidden rule from observed outcomes of others, then acts". It also already studies the sample-size axis.
- What remains: the hidden object is a single classifier over feature vectors, not a staged process with queues and channels; samples number in the tens to thousands, not 0–5; no prior carried over from other institutions; no LLM.
- Verification: Full text via fetch of the ar5iv HTML copy. Venue taken from search listing, not from the paper page.

### 6. Sequential Strategic Screening

- Authors: Lee Cohen, Saeed Sharifi-Malvajerdi, Kevin Stangl, Ali Vakilian, Juba Ziani
- Venue and date: ICML 2023, PMLR 202:6279–6295; arXiv 2301.13397.
- URL: https://proceedings.mlr.press/v202/cohen23a.html
- What is represented: a screening process of several classifiers applied either all at once or one after another.
- Inferred: NOT VERIFIED; the abstract implies agents know the order of tests.
- Actions: cost-minimising manipulation; in the sequential case agents "zig-zag" between classifiers.
- LLM agents: no. Transfer: no.
- Main result as read: sequential pipelines are more manipulable; an agent can pass while far from the intersection of the positive regions; the paper gives a manipulation-robust pipeline construction.
- Overlap: an outside actor exploiting the stage structure of an institutional process. This is the nearest formal precedent for "recipient as a pipeline".
- What remains: the pipeline is given, not inferred; no capacity, queue or routing; no LLM.
- Verification: Abstract only.
- Related, search snippet only: "Bayesian Strategic Classification" by the same five authors (NeurIPS 2024, arXiv 2402.08758), where agents hold a common prior over the deployed classifier and the learner chooses how much to reveal. Not opened.

### 7. How Strategic Agents Respond: Comparing Analytical Models with LLM-Generated Responses in Strategic Classification

- Authors: Tian Xie, Pavan Rauch, Xueru Zhang
- Venue and date: arXiv 2501.16355 v2, revised 26 Sep 2025. Venue not stated.
- URL: https://arxiv.org/abs/2501.16355
- What is represented: five settings (hiring, loan approval, law school admission, income, public assistance), each with a logistic scoring policy whose exact form the agents do not see.
- Inferred and by whom: the LLM supplies an effort allocation from its prior knowledge of the domain; no observations of the institution.
- Actions: about 1,000 simulated agents per setting ask GPT-4o, GPT-4.1 or GPT-5 how to allocate effort across features.
- LLM agents: LLMs as advisers. Transfer: not tested as such.
- Main result as read: LLM-guided allocations raise scores and qualification about as much as the theoretical best response, sometimes more; allocations are more varied and more balanced; GPT-5 does best.
- Overlap: an LLM choosing actions against an unseen institutional rule from zero observations. This is the LLM-era baseline for the "0 observations" end of the PRAXIS transfer claim.
- What remains: a single scoring rule; no process; no update from observations; no comparison across institutions.
- Verification: Full text via fetch (first 100,000 of 108,387 characters).

### 8. Making Talk Cheap: Generative AI and Labor Market Signaling

- Authors: Anaïs Galdin, Jesse Silbert
- Venue and date: arXiv 2511.08785, November 2025 (job market paper per search snippet).
- URL: https://arxiv.org/abs/2511.08785
- What is represented: Freelancer.com; workers choose effort and bid on written proposals; employers pick from consideration sets. About 61,000 job posts, 2.7 million applications, 212,000 workers.
- Inferred: workers' beliefs about hiring probability are set equal to empirical hiring rates.
- LLM agents: no; an LLM scores proposal text.
- Main result as read: with costless writing, bottom-quintile workers are hired 14% more and top-quintile workers 19% less; wages fall about 5%.
- Overlap: empirical evidence that cheap actions lose value when the recipient's screening adapts — the "obvious action is ineffective" mechanism at market scale.
- What remains: no agent reasoning; no process inference.
- Verification: Full text via fetch, first 100,000 of 242,236 characters only.

### 9. Building AI Agents to Improve Job Referral Requests to Strangers

- Authors: Ross Chu, Yuting Huang
- Venue and date: arXiv 2601.10726 v1, December 2025. Preprint.
- URL: https://arxiv.org/abs/2601.10726
- What is represented: 17,542 referral-request posts and 27,150 comments from the Blind "Jobs & Referrals" channel, February–November 2024.
- Inferred and by whom: a fine-tuned sentence transformer predicts whether a post receives at least one referral offer (AUROC 0.681).
- Actions: an LLM rewrites the request, with retrieved successful examples.
- LLM agents: yes. Transfer to unseen companies: not tested; company names masked.
- Main result as read: predicted success of weaker requests rises 5.5 points with retrieval; stronger requests are unchanged.
- Overlap: an agent acting on the referral channel with a learned predictor of recipient response.
- What remains: the recipient is an aggregate text-response proxy, not a process; no choice between referral and application; outcomes are predicted, not observed.
- Verification: Full text via fetch.

### 10. Where Knowledge and Authority Sit Changes What an Agent Benchmark Can Resolve (Incognita)

- Authors: Dan C. Hsu, Luke Lu
- Venue and date: poster at the NeurIPS 2026 workshop "Can We Trust AI Evaluation? Robustness, Causality, and Risk in Modern AI Assessment", 11 Dec 2026.
- URL: https://neurips.cc/virtual/2026/178383
- What is represented: 18 customer-service tasks under three access settings — direct access, one known intermediary, and six role-isolated participants "whose capabilities the agent must discover".
- Inferred and by whom: the agent must discover who holds which fact, tool or permission.
- LLM agents: yes; four models, 864 trials. Transfer: not reported.
- Main result as read: distributed access lowered success for every model; gpt-5.6-sol reached 0.65, 0.11 below its centralised score.
- Overlap: discovering the routing structure of an organisation at test time, with the task held fixed. Close to "recipient as routing and hand-offs".
- What remains: abstract-level evidence only; the agent is the service agent, not an outside customer; no cost-based channel choice; no cross-organisation transfer.
- Verification: Abstract only (NeurIPS virtual-site listing). Full paper not read.

### 11. Beyond the All-in-One Agent: Benchmarking Role-Specialized Multi-Agent Collaboration in Enterprise Workflows (EntCollabBench)

- Authors: Tao Yu, Hao Wang, Changyu Li, Shenghua Chai, Minghui Zhang, Zhongtian Luo, Yuxuan Zhou, Haopeng Jin, Zhaolu Kang, Jiabing Yang, YiFan Zhang, Xinming Wang, Hongzhu Yi, Zheqi He, JingShu Zheng, Xi Yang, Yan Huang, Liang Wang
- Venue and date: arXiv 2605.08761 v1, 9 May 2026.
- URL: https://arxiv.org/abs/2605.08761
- What is represented: a simulated enterprise of 11 role-specialised agents in six departments with permission isolation; workflow and approval task subsets.
- Inferred: roles are given, but task instructions state business goals only, so agents must work out responsibility boundaries and the next role to hand to.
- LLM agents: yes. Agent position: inside. Transfer: not addressed in the portion read.
- Main result as read: best model 62.00% average accuracy; on multi-step workflows 78.33% subtask accuracy but 50.00% task accuracy.
- Overlap: routing and hand-off inference inside an organisation.
- What remains: insider; no outside actor; no transfer.
- Verification: Full text via fetch, first 100,000 of 190,772 characters; limitations section not read.

### 12. Workflow and process induction from sparse traces (three related items)

a. Workflow Discovery from Dialogues in the Low Data Regime
- Authors: Amine El Hattami, Stefania Raimondo, Issam Laradji, David Vazquez, Pau Rodriguez, Chris Pal
- Venue and date: arXiv 2205.11690, v2 11 Feb 2023. Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2205.11690
- Read: extracts the action sequence used to resolve a customer-support dialogue (ABCD dataset) with a sequence-to-sequence model conditioned on possible actions; reports improved zero-shot and few-shot transfer to unseen domains, within ABCD and across datasets. No numbers on the page.
- Verification: Abstract only.

b. Turning Conversations into Workflows: A Framework to Extract and Evaluate Dialog Workflows for Service AI Agents
- Authors: Prafulla Kumar Choubey, Shiva Kumar Pentyala, Chien-Sheng Wu, Xiangyu Peng, Shilpa Bhagavath (Caiming Xiong also listed)
- Venue and date: arXiv 2502.17321 v1, 24 Feb 2025. A search result points to Findings of ACL 2025; NOT VERIFIED.
- URL: https://arxiv.org/abs/2502.17321
- Read: extracts a branching workflow (steps, preconditions, sub-flows) per intent from 25–75 selected conversations with a question-answer chain-of-thought method; 12.16% average macro-accuracy gain. The workflow is then run by a simulated service agent; the customer bot never consults it. No unseen-organisation test.
- Verification: Full text via fetch, first 100,000 of 108,162 characters.

c. Learning POMDP World Models from Observations with Language-Model Priors (Pinductor)
- Authors: Valentin Six, Frederik Panse, Mathis Fajeau, Lancelot Da Costa, Mridul Sharma, Alfonso Amayuelas, Tim Z. Xiao, David Hyland, Philipp Hennig, Bernhard Schölkopf
- Venue and date: arXiv 2605.13740 v2, revised 4 Nov 2026.
- URL: https://arxiv.org/abs/2605.13740
- Read: an LLM writes executable POMDP components (transition, observation, reward, initial state) from 10 offline trajectories plus 3 online episodes, scored by a particle-filter likelihood; actions come from a belief-space planner. Environments: MiniGrid, a Blocks World, MineSweeper. Competitive with a baseline that sees hidden states. No transfer experiment; no social or organisational environment.
- Verification: Full text via fetch, first 100,000 of 211,535 characters.

- Joint overlap: these show that "induce a hidden process model from a handful of traces, then plan against it" is an existing method family. Item (a) already claims cross-domain few-shot transfer of workflow extraction.
- What remains: the induced model serves the provider or a gridworld agent. None is used by an outside party to choose among actions directed at an institution, and none has the institution's delayed, sparse, often absent feedback.
- Also seen, search snippet only: LLM process-discovery work from the process-mining community (arXiv 2408.17316 and 2510.07161 on domain knowledge in discovery; 2504.21074 on semantics-aware process mining; 2403.04327 ProMoAI). All work from full event logs or text descriptions held by the process owner. Not opened.

### 13. Agent Benchmarks Fail Public Sector Requirements

- Authors: Jonathan Rystrøm, Chris Schmitz, Karolina Korgul, Jan Batzner, Chris Russell
- Venue and date: arXiv 2601.20617 v1, 28 Jan 2026. A search result shows an AAAI-hosted proceedings entry (IASEAI); NOT VERIFIED.
- URL: https://arxiv.org/abs/2601.20617
- Read: reviews about 1,300 agentic benchmark papers (1,304 in the introduction, 1,312 in the methods) against six criteria, including "process-based". No benchmark meets all; only eight process-based public-sector benchmarks found. Focus is on agents inside public bodies. It names no benchmark for citizen-side navigation of administrative processes.
- Overlap: independent survey evidence that outside-in bureaucracy navigation has no benchmark as of January 2026. This supports the gap.
- Verification: Full text via fetch, first 100,000 of 110,349 characters.

### 14. Supporting items, read at lower depth

- Harder Than the Task: From Technical to Organizational Difficulty in AI Benchmarking. Victor Barres, Aden Barton, Nicolai J. Foss, Henrik M. Nielsen. arXiv 2611.03494, 2 Nov 2026. Position paper; a taxonomy from organisation theory (interdependence, distributed knowledge, differentiated authority); fewer than one quarter of prominent benchmarks claim any organisational dimension. Insider framing. Verification: abstract only.
- Many SWE-bench-Passing PRs Would Not Be Merged into Main. Parker Whitfill, Cheryl Wu, Joel Becker, Nate Rush. METR research note, 10 March 2026. https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/ Four maintainers reviewed 296 AI pull requests blind; automated pass rate about 24.2 points above maintainer merge rate. Agents were given one attempt and no agent inferred maintainer expectations. Shows the "passes the visible check, fails the recipient's real process" pattern in open source. Verification: full note via fetch.
- Strategic Hiring under Algorithmic Monoculture. Jackie Baek, Hamsa Bastani, Shihan Chen. arXiv 2502.20063 v2, 18 Feb 2026. Firms, not applicants, are strategic; congestion from a shared scoring algorithm. Not an outside-actor model. Verification: fetch, first 100,000 of 195,093 characters.
- Beyond IVR: Benchmarking Customer Support LLM Agents for Business-Adherence (JourneyBench). Balaji, Mishra, Sachdeva, Agrawal (first names not captured). arXiv 2601.00596, 2 Jan 2026. Procedures are graphs given to a company-side agent. Not hidden, not outside. Verification: fetch, first 100,000 of 120,781 characters.
- Era by Eon: Benchmarking Enterprise Agents on Hidden Knowledge. Benjamin Gruenbaum, Doron Porat, Assaf Natanzon, Roy Zavida, Chen Dinachi, Or Itzahary. arXiv 2609.30055, 24 Sep 2026. Hidden facts (not procedures) inferred by cross-referencing company records; best agent 18 of 24 attempts. Verification: abstract only.
- Memphis: A Case Study in Seeding an Agent Task from a Model's Real-World Attempt. Ibrahim A. Ahmed, Ahmed Sameh Khalil. arXiv 2611.29824, 22 Nov 2026. An agent acts on suppliers and workers from outside; a hint about where to buy and who can do the work raises output from 1.0 to 9.2 lamps for one model. Evidence that outside-in knowledge of who can do what dominates outcomes; no inference method. Verification: abstract only.
- Artificial Institutions: How Institutional Design Shapes LLM Simulations. Maxim Chupilkin. arXiv 2608.04020. Market rules are varied and given; nothing is inferred. Not relevant beyond terminology. Verification: abstract only.

---

## Part 3 — Query log

All queries run on 2026-12-16 through web search (US results). No personal or project names were used.

| # | Query | What it returned |
|---|---|---|
| 1 | LLM agent bureaucracy navigation benchmark | Rystrøm et al. 2601.20617 (public-sector benchmark review); SOP-Maze listing; World of Workflows. No citizen-side navigation benchmark. |
| 2 | institutional navigation LLM agent | A 2024 organisational-navigation chatbot paper, campus chatbots, InsNet-CRAFTY institutional simulation, indoor navigation. Nothing on inferring institutional process. |
| 3 | workflow induction from few observations LLM | SWIFT 2604.25012, Pinductor 2605.13740, Agent Workflow Memory 2409.07429, FlowBot 2604.26258, WISE-Flow 2601.08158, WorkflowView 2606.14654. All about the agent's own workflows or gridworld models. Only Pinductor opened. |
| 4 | process discovery large language models sparse | 2408.17316 and 2510.07161 (domain knowledge in discovery), 2504.21074 (semantics-aware process mining), 2510.09732 (sublogs). All from the process owner's logs. None opened. |
| 5 | strategic application behavior congestion matching market | Arnosti, Johari and Kanoria (2021); a matching-queues paper (arXiv 2006.08863, by Yan, Castro and co-authors — not the Arnosti paper, checked by fetch); decentralised admissions. |
| 6 | agent infers organizational process hidden benchmark | Harder Than the Task 2611.03494; InfoOrgBench 2611.10600; Era by Eon 2609.30055; World of Workflows; Incognita (NeurIPS 2026 workshop). |
| 7 | recipient process model agent action selection | Nothing relevant (generic action-selection pages and patents). |
| 8 | escalation path inference customer support agent benchmark | A vendor escalation-routing report (fin.ai), JourneyBench 2601.00596, arXiv 2607.01426 on service-agent control, vendor glossaries. No escalation-path inference benchmark. |
| 9 | LLM agents job applications congestion employers screening AI-written applications equilibrium paper | Arnosti et al.; Galdin and Silbert 2511.08785; Baek, Bastani and Chen 2502.20063; an NBER conference paper on AI agents in markets (not opened); a residency-application congestion paper (not opened). |
| 10 | strategic classification large language models agents best respond to decision rule LLM | Xie, Rauch and Zhang 2501.16355; 2511.06979 (LLMs in place of bi-level optimisation, not opened); 2506.01936 (revealing classifiers online, not opened). |
| 11 | LLM agent open-source contribution process implicit maintainer expectations pull request acceptance agent benchmark | METR note; empirical studies of agent pull requests (2509.14745, 2601.15195, 2602.02345, not opened); a community "ContribArena" forum post. No agent that infers a project's contribution process. |
| 12 | LLM agent benefits application visa administrative procedure navigation benchmark citizens government services agent | Rystrøm et al. again; a vendor visa-form template. No benchmark. |
| 13 | strategic classification opaque classifier agents learn decision rule from observed outcomes ("in the dark" / "information discrepancy" / "Bayesian strategic classification") | Strategic Classification in the Dark (2102.11592). |
| 14 | LLM agent acting on behalf of user navigates customer service of a company refund dispute benchmark consumer-side agent | KnownLieBench 2608.26372, DRIP-R 2605.07699, ECom-Bench 2507.05639, 2512.24415. All model the company's agent; none opened. |
| 15 | LLM job seeker agent simulation referral versus cold application hiring pipeline stages recruiter attention agent-based | Chu and Huang 2601.10726; MockLLM 2405.18113; an agent-based referral-network model 2410.09698 (not opened). No referral-versus-application study with LLM agents. |
| 16 | LLM agent infer hidden rules of institution from few interactions transfer to unseen organizations world model 2026 arXiv | 2605.12411 (predicting unfamiliar counterparts from few games), TTExplore 2605.24828, Schema 2609.39140, IDEA/RULEARN 2408.10455, Social Contract AI 2310.17769. Hidden-rule inference exists for puzzles, games and norms; none for institutions. None opened. |
| 17 | customer channel choice service systems strategic customers queueing game call center online chat equilibrium | Queueing-game literature (Naor 1969 lineage; omnichannel queueing games; rational retrials; 2602.13998 on channel mix with chatbots). Not opened; see "not verified". |
| 18 | Coles Kushnir Niederle "Preference Signaling in Matching Markets" … | The AEJ: Micro 2013 paper and its NBER version. |
| 19 | algorithmic recourse unknown model few queries black-box decision system individuals infer | Recourse under black-box access (FARE, PEAR, a recourse survey, 2605.31272). Query-efficient recourse exists; none has the individual infer the model from a handful of observations. Not opened. |
| 20 | process mining LLM process model discovery from text or few traces … | ProMoAI 2403.04327, Kourani et al. benchmark 2412.00023, 2509.15336, Pragmos 2604.27311. Process-owner side. Not opened. |
| 21 | workflow discovery from dialogues customer support … | Hattami et al. 2205.11690; Choubey et al. 2502.17321; 2405.01403; 2610.14346. |
| 22 | LLM "institutional" OR "organizational" theory of mind … | Sotopia-ToM 2605.02307, GroupToM-Bench 2606.04184, OmniToM 2605.26322. Individual or group minds; no organisation-as-process. Not opened. |
| 23 | AI agent auto-apply job applications "easy apply" LLM agent study … | Vendor and press pieces only. No study of auto-apply agents' callback rates found. |
| 24 | recruiter limited attention application order screening capacity … | Cowgill and Perkowski (IZA DP 17004), Wolthoff (Toronto WP 522), Kessler, Low and Sullivan (NBER 25800). Not opened. |
| 25 | LLM agents simulate organization response to predict outcome of actions before acting … | Memphis 2611.29824; world-model-as-tool papers (2601.03905, 2610.30488 and others). No organisational world model for outside actors. |
| 26 | LLM agent benchmark navigating organization from outside hidden approval process … (extended search) | EntCollabBench 2605.08761, ORGWorld, TheAgentCompany, 2606.17519. All insider. "None of these sources covers an outside requester." |
| 27 | "Sequential Strategic Screening" … | Cohen et al., ICML 2023; a 2026 follow-up 2605.04202 (not opened). |
| 28 | "Bayesian Strategic Classification" … | Cohen et al., NeurIPS 2024 (not opened). |

---

## Part 4 — Not verified

- Whether ORGWorld's rules differ between its 56 companies, and the contents of its Appendices H–N.
- Figures in every paper (the fetch tool sees captions only).
- Coles, Kushnir and Niederle beyond the abstract; the JEP article on the AEA signalling mechanism was not found or read.
- Arnosti, Johari and Kanoria beyond the abstract and introduction.
- Sequential Strategic Screening and Bayesian Strategic Classification beyond abstract or snippet, including what agents are assumed to know.
- Incognita beyond its listing abstract.
- The queueing-game literature on strategic customers and channel choice: seen in search results only. This is the least-covered field in this audit, and a formal model of "customer infers queue discipline and picks a channel" may exist there.
- The recruiter-attention economics papers in query 24.
- Published venues for Hardt et al., Hattami et al., Choubey et al. and Rystrøm et al.
- Absence claims rest on 28 queries. They show that nothing surfaced, not that nothing exists.
