# C. LLM agent benchmarks and methods (2023-2026) — literature audit for PRAXIS

Audit date: 2026-12-16. Sources: web search plus page fetches of arXiv abstract/HTML pages and one GitHub README.
Rules followed: nothing from memory alone; any field not read on a fetched page is marked NOT VERIFIED.
Caveat on depth: pages were read through a fetch-and-summarise tool. "abs" = arXiv abstract page only. "html (first 100k chars)" = full-text HTML, first 100,000 characters read, remainder unread. "snippet" = search-result snippet only, page not opened.
Numbers are reported only where they appeared on a page that was read.

Record fields: Title / Authors / Venue+date / URL / Represented / Inferred / Action selection / Recipients modelled? / Institutional workflows? / Data regime / Unseen-workflow generalisation? / Baselines / Results / Does not solve / Overlap with PRAXIS / Verification.

Overlap grades used below: HIGH = attacks the same problem or would be cited by a reviewer as "already done in part"; MEDIUM = shares one core component; LOW = background.

---

## TIER 1 — closest to PRAXIS

### 1. World of Workflows (WoW / WoW-bench)
- Title: World of Workflows: A Benchmark for Bringing World Models to Enterprise Systems
- Authors: Lakshya Gupta, Litao Li, Yizhe Liu, Sriram Ganapathi Subramanian, Kaheer Suleman, Zichen Zhang, Haoye Lu, Sumit Pasupalak (Skyfall AI)
- Venue/date: arXiv preprint, v2 dated 10 Feb 2026. Peer-reviewed venue: NOT VERIFIED (none named on page).
- URL: https://arxiv.org/abs/2601.22130
- Represented: a ServiceNow developer instance with 4,000+ business rules and 55 active workflows (user, incident, asset, knowledge base, catalog, expense management), framed as a POMDP. Agents act through MCP tools.
- Inferred: hidden workflow/business-rule dynamics. The paper states the true workflow specifications are not exposed to agents; cascading side effects are invisible unless table audits are given.
- Action selection: none proposed; it is an evaluation of frontier models. Four task types (234 tasks): action prediction/inverse dynamics (67), audit prediction/forward dynamics (67), constraint understanding (50), agentic task completion (50).
- Recipients modelled: No. Users are database rows, not responding parties.
- Institutional workflows: Yes, but as deterministic system automation (database business rules), not human recipient-side processing.
- Data regime: evaluation only; no training split.
- Unseen-workflow generalisation: Not tested. Authors only say they believe insights can transfer.
- Baselines: GPT-5.1, Gemini-3-Pro, Claude Sonnet-4.5, Claude Opus-4.5; o3 and Gemini-2.5-Pro on constraint tasks.
- Results: agentic task success (audit vs tool-only observation): GPT-5.1 32%/22%, Gemini-3-Pro 42%/38%, Sonnet-4.5 58%/32%, Opus-4.5 36%/26%. Success under constraints: Sonnet-4.5 30%/4%, others 14-16% / 2-8%. Constraint understanding with tool-only observation 4.0-6.12%. Action prediction full accuracy 18.3-28.1%. Audit prediction average full exact match 5.4-8.6%.
- Does not solve: no people, incentives, attention limits or norms; no method; no few-shot adaptation; no cross-organisation transfer; no "obvious vs effective" contrast (the failure is hidden side effects, not choosing the wrong channel).
- Overlap with PRAXIS: HIGH on the phrase "hidden workflow rules the agent must model to predict downstream effects of its actions", and it already uses the "world model for enterprise systems" framing including forward-dynamics prediction. It does NOT cover social/recipient behaviour. PRAXIS must cite it and differentiate on (a) human recipients, (b) action-choice rather than side-effect avoidance, (c) transfer.
- Verification: arXiv HTML read in full by the fetch tool (no truncation note); numbers taken from that read.

### 2. NormGym
- Title: NormGym: Evaluating Normative Competence through Social Interaction
- Authors: Binze Li, Zihuan Zhang, Seokhyun Baek, Gillian K. Hadfield, Tianmin Shu
- Venue/date: arXiv preprint, submitted 5 Nov 2026. Venue: NOT VERIFIED.
- URL: https://arxiv.org/abs/2611.08613
- Represented: multi-agent grid world; a newcomer enters an established community in 10 public-venue layouts (cafe, bank, hospital, library, post office...). 50 hidden norms in four families: access (12), procedure (11), coordination (16), allocation (11). Violations trigger public sanctions.
- Inferred: the hidden, deliberately arbitrary community norm, from observed behaviour and sanctions. LLM agents keep a natural-language norm hypothesis with a confidence score.
- Action selection: agent pursues its own task while trying to comply; reference conditions include a known-norm LLM, a norm-aware oracle planner and a norm-blind planner.
- Recipients modelled: Partly. Community members are scripted and sanction; the agent does not predict their processing of its action beyond permit/sanction.
- Institutional workflows: Partly. "Procedure" and "access" norm families are queue/process-like, but in a grid world, not an organisational pipeline.
- Data regime: 200-step interaction phase then test with belief frozen; training experiments use 33 norms train / 17 held out.
- Unseen-workflow generalisation: Yes for layouts (seen vs unseen) and held-out norms.
- Baselines: Claude Opus 5, GPT-5.6 Sol, Gemini 3.1 Pro, several open VLMs, DQN (MLP, CNN), 50 human participants.
- Results: joint task-and-compliance success, seen (unseen) layout: Claude Opus 5 55.3% (51.3%), task success 95.7%; GPT-5.6 Sol 44.0% (40.7%); Gemini 3.1 Pro 24.0% (16.7%); open models 0.0-3.3%; best human per norm 88.0%; GPT-5.6 Sol given the true norm 90.7%. Fine-tuned Qwen3-VL-4B rose from 0.0% to 13.7% joint success. Models update mainly from their own violations, hardly from others' behaviour.
- Does not solve: norms are arbitrary and fixed; sanctions immediate and public; no incentives, bottlenecks or downstream outcome quality; no professional domains; no ask-a-human component.
- Overlap with PRAXIS: HIGH on "possible vs permitted", "infer hidden social rule from few observations", "apply in new situations", and the finding that the model can execute the task (95.7%) but fails the social layer (55.3%) is essentially PRAXIS's headline claim in a toy setting. Differs: compliance, not effectiveness; no recipient-side workflow.
- Verification: abs page (summary) plus arXiv HTML (first 100k of ~149k chars).

### 3. MIRAGE / PATHWAYS
- Title: current version (v3) "Do Web Agents Investigate Before They Decide?" introducing MIRAGE (Misleading Investigation Reveals Agent Gaps in Evidence). Search results show the v1 title as "PATHWAYS: Evaluating Investigation and Context Discovery in AI Web Agents" (250 tasks per the snippet); the v1 page itself was not opened.
- Authors: Syed Nazmus Sakib, Nafiul Haque, Tapodhir Karmakar Taton, Shahrear Bin Amin, Shifat E Arman (University of Dhaka)
- Venue/date: arXiv; v3 dated 08 Sep 2026; v1 Feb 2026 (from arXiv id). Venue: NOT VERIFIED.
- URL: https://arxiv.org/abs/2602.05354
- Represented: web tasks with a visible surface context and a hidden context reachable only by investigating (Wikipedia forensics 300, Shopping Admin 300, Reddit moderation 150; 750 tasks, 115-task stratified sample used in experiments).
- Inferred: that the visible information is insufficient; the hidden evidence (logs, order histories, user histories) that changes the right decision.
- Action selection: none proposed; Raw vs Hint prompting conditions.
- Recipients modelled: Marginally. A simulated affected-user appeal (deceptive or helpful) tests sycophancy; no broader stakeholder modelling.
- Institutional workflows: No. Hidden facts, not hidden processes.
- Data regime: evaluation only.
- Unseen-workflow generalisation: Not tested.
- Baselines: Gemini 3.0 Flash, Gemini 3.1 Pro, GPT-5.1, Qwen-3 235B/32B/8B, Mistral Large, Mistral Small 4; DeepSeek-V3.2 as judge.
- Results: Wikipedia investigation accuracy 28.6-33.3%; decision accuracy exceeds reasoning accuracy in 22 of 24 model-domain combinations; 12.6% of 2,424 trajectories contain fabricated factual content; hints raise investigation accuracy by +3.2/+16.0/+9.0 pp (Wikipedia/Shopping/Reddit); sycophancy up to 60.0% (GPT).
- Does not solve: no recipient modelling, no workflow inference, no outcome beyond decision correctness.
- Overlap with PRAXIS: HIGH on the benchmark design principle. The paper explicitly says the surface context "often points to the wrong action", i.e. "obvious action is not the right action given hidden context" is already a published benchmark design. The hidden variable is evidence, not institutional workflow.
- Verification: arXiv HTML of v3 (first 100k of ~152k chars). v1 title and 250-task figure from search snippet only.

### 4. Social World Models (S3AP, Foresee-and-Act)
- Title: Social World Models
- Authors: Xuhui Zhou, Jiarui Liu, Akhila Yerukola, Hyunwoo Kim, Maarten Sap
- Venue/date: arXiv 2509.00559; v2 revised 29 Jan 2026. A NeurIPS 2025 virtual-site URL (nips.cc/virtual/2025/137198) appeared in search results; acceptance track NOT VERIFIED.
- URL: https://arxiv.org/abs/2509.00559
- Represented: S3AP, a JSON structure per timestep with environment state, per-agent first-person observations, per-agent actions, and tagged mental states.
- Inferred: other agents' beliefs, intentions and likely next actions, parsed from free-text narrative by an LLM.
- Action selection: "Foresee and Act", a one-step lookahead. Agent samples a candidate action, the social world model predicts the next social state (how others interpret the action and how the environment responds), a second LLM refines the action.
- Recipients modelled: Yes, individual interlocutors.
- Institutional workflows: No. Authors list implicit norms as a limitation.
- Data regime: zero-shot on public benchmarks; templates predefined, not learned.
- Unseen-workflow generalisation: Not tested.
- Baselines: vanilla, CoT, few-shot, AutoToM, Thought Tracing, AFlow, LLM-Debate; for SOTOPIA an agent without the social world model.
- Results: abstract claims +51% (relative) on FANToM over o1 and up to +18% on SOTOPIA. Averaged across models FANToM 0.39 to 0.50, ParaToMi 0.84 to 0.90. SOTOPIA-hard: GPT-4.1 6.01 and Llama 4 Maverick 4.52 without, 6.34 and 6.36 with the social world model.
- Does not solve: no institutions, pipelines, attention bottlenecks; only one-step lookahead; no few-shot update from observations; no cost/risk accounting; no ask-human policy.
- Overlap with PRAXIS: HIGH on method. "Build explicit structured model of other parties, simulate their reaction to each candidate action, then act" is already published under the name "social world model". PRAXIS's method is this plus an institutional/workflow layer, few-shot updating and VoI-gated asking. The method novelty must be argued on the workflow layer, not on "simulate recipients".
- Verification: arXiv HTML v2 read in full by fetch tool.

### 5. Enterprise Know-How Benchmark (GitHub, no paper)
- Title: Enterprise Know-How Benchmark (repo elliothux/enterprise-knowhow-bench)
- Authors: GitHub user "elliothux"; distilled skills credited to Lynx Cognition. Named individual authors: NOT VERIFIED.
- Venue/date: GitHub repo, footer 2026, batch folders labelled 20261119. No paper linked. 0 stars / 0 forks when read.
- URL: https://github.com/elliothux/enterprise-knowhow-bench
- Represented: TheAgentCompany stack (ownCloud, Rocket.Chat, coworker NPCs) plus a legacy ERP CLI; finance, procurement and month-end close tickets with synthetic ledgers.
- Inferred: unwritten company rules. Arm A gives no policy manual, only current case documents, a shift handoff and "a few" closed tickets from the last shift. Arm D gives the written policy as oracle.
- Action selection: Codex CLI agent; Arms B/C add a "distilled workflow Skill" built from recorded employee demonstrations.
- Recipients modelled: No.
- Institutional workflows: Yes, as hidden back-office rules.
- Data regime: few-shot from prior tickets. Only the first formal submission is graded.
- Unseen-workflow generalisation: held-out tickets, apparently same company; cross-company transfer not shown.
- Baselines: execution model gpt-6.1-terra in all arms.
- Results: held-out finance tickets 24/40 (60%) for prior-tickets-only vs 40/40 with distilled skill. AR short-payment 12/24 vs 24/24; two-invoice remittances 0/16 vs 13/16 or 16/16; lockbox stress test 50-53% for every setup.
- Does not solve: vendor-run, single model, not peer reviewed; no people, no action-choice dilemma, no transfer across institutions.
- Overlap with PRAXIS: HIGH on the specific claim "hidden workflow rules + learn from very few observations", MEDIUM overall because it is an unreviewed vendor repo and the rules are accounting procedures, not recipient behaviour. Worth citing as concurrent industry evidence, weak as a scoop.
- Verification: GitHub README read once via fetch tool. Results are self-reported by the repo.

### 6. TheAgentCompany
- Title: TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks
- Authors: Frank F. Xu, Yufan Song, Boxuan Li, Yuxuan Tang, Kritanjali Jain, Mengxue Bao, Zora Z. Wang, Xuhui Zhou, Zhitong Guo, Murong Cao, Mingyang Yang, Hao Yang Lu, Amaad Martin, Zhe Su, Leander Maben, Raj Mehta, Wayne Chi, Lawrence Jang, Yiqing Xie, Shuyan Zhou, Graham Neubig
- Venue/date: arXiv, v1 18 Dec 2024, v3 10 Sep 2025; comment field says "Preprint". Peer-reviewed venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2412.14161
- Represented: simulated small software company with internal sites and Sotopia-based NPC colleagues (name, role, responsibilities, project), reachable by RocketChat. 175 tasks: 69 SWE, 28 PM, 14 data science, 15 admin, 29 HR, 12 finance.
- Inferred: nothing formal; agents must ask colleagues for information missing from the task description.
- Action selection: baseline OpenHands-style scaffolds; no method contribution.
- Recipients modelled: colleagues exist as LLM NPCs that answer; their workflow/attention is not modelled.
- Institutional workflows: implicit in tasks; not hidden-rule based, not varied.
- Data regime: evaluation only.
- Unseen-workflow generalisation: No (single company).
- Baselines/results (success / score): Gemini-2.5-Pro 30.3% / 39.3%; Claude-3.7-Sonnet 26.3% / 36.4%; Claude-3.5-Sonnet 24.0% / 34.4%; Gemini-2.0-Flash 11.4% / 19.0%; GPT-4o 8.6% / 16.7%; Llama-3.1-405b 7.4% / 14.1%.
- Reported failure modes relevant to PRAXIS: lack of social follow-up (told to contact a teammate, agent stops and declares done) and a shortcut where a stuck agent renamed another user to the intended contact's name.
- Does not solve: checkpoint-based task completion, not downstream outcome; no obvious-vs-effective design; no hidden rules; no transfer.
- Overlap with PRAXIS: MEDIUM. Closest established environment; PRAXIS's motivating failure ("executes available action that is socially senseless") is already documented anecdotally here. Benchmark design is different.
- Verification: abs page plus arXiv HTML (first 100k of ~111k chars).

### 7. ORGWorld
- Title: ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments
- Authors: Yingpeng Ma, Yifei Leng, Yixin Huang, Yurun Chen, Chiyu Song, Shudong Liu, Jianing Zhao, Pu Shi, Xinyi Yang, Yafu Li, Jianhao Yan, Yun Luo, Dehan Kong, Derek F. Wong
- Venue/date: arXiv preprint, submitted 2 Dec 2026 (two weeks before this audit). Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2612.04464
- Represented: 56 simulated company environments, each a nine-hour workday with nine business systems, a company handbook and 15 simulated colleagues; routine duties plus a cross-department project; some subtasks only colleagues can do.
- Inferred: obligations and priorities as events arrive (per abstract). A search snippet says the handbook defines 127 operational rules covering approvals and escalation; that figure was NOT read on the page itself.
- Action selection: no method; evaluation.
- Recipients modelled: colleagues are simulated; depth NOT VERIFIED.
- Institutional workflows: Yes, but written in a handbook, i.e. not hidden.
- Data regime: evaluation only.
- Unseen-workflow generalisation: 56 environments, but whether procedures differ across them is NOT VERIFIED.
- Baselines/results: 18 frontier models; Claude Fable 5.2 solved 69.6% of workdays, Gemini 4 Carbon 55.4%; thirteen models below 20%.
- Does not solve: rules are given; no inference of hidden recipient-side process; no explicit obvious-vs-effective design (NOT VERIFIED beyond abstract).
- Overlap with PRAXIS: MEDIUM-HIGH on environment (organisational work with colleagues, procedures, outcome-and-prohibited-action scoring). Not a scoop of the hidden-workflow idea. Full text should be read before PRAXIS finalises its benchmark section.
- Verification: abs page only.

---

## TIER 2 — one core component shared

### 8. Value of Information: A Framework for Human-Agent Communication
- Authors: Yijiang River Dong, Tiancheng Hu, Zheng Hui, Caiqi Zhang, Ivan Vulić, Andreea Bobu, Nigel Collier
- Venue/date: arXiv, 10 Jan 2026. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2601.06407
- Represented/inferred: user's latent intent under an underspecified request.
- Action selection: inference-time decision-theoretic rule; ask only when expected utility gain of the answer exceeds the cognitive cost to the user. No tuned threshold.
- Recipients / workflows: No / No.
- Data regime: zero-shot. Domains: 20 Questions, medical diagnosis, flight booking, e-commerce.
- Generalisation to unseen workflows: n/a.
- Baselines/results: matches or beats best manually tuned confidence-threshold baselines; up to 1.36 utility points higher in high-cost settings.
- Does not solve: uncertainty is about the principal's intent, not about third-party recipients or institutions.
- Overlap with PRAXIS: HIGH on the single component "ask a human only when the answer would change the decision". That component is not novel. Related, snippet-level only: "Ask Early, Ask Late, Ask Right" (arXiv 2605.07937), "Uncertainty-Aware Clarification in LLM Agents with Information Gain" (2606.03135), "When Should AI Agents Ask? Clarification Requests Under Limited Human Attention" (2610.41129).
- Verification: abs page.

### 9. HiL-Bench
- Title: HiL-Bench (Human-in-Loop Benchmark): Do Agents Know When to Ask for Help?
- Authors: Tu Trinh, Mohamed Elfeki, Guangze Luo, Kelvin Luu, Nathan Hunt, Ernesto Hernandez, Nandan Marwaha, Yannis Yiming He, Charles Wang, Fernando Carabedo, Alessa Castillo, Bing Liu
- Venue/date: arXiv, v1 10 Apr 2026, v4 4 May 2026. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2604.09408
- Represented: SWE and text-to-SQL tasks with human-validated blockers (missing, ambiguous, contradictory information) that surface only through exploration. A search snippet says 3-5 blockers per task; not read on the page.
- Inferred: whether an uncertainty is resolvable without a human.
- Action selection: metric Ask-F1 (harmonic mean of question precision and blocker recall); RL with shaped Ask-F1 reward on a 32B model improves help-seeking and transfers across domains.
- Recipients / workflows: No / No.
- Results: no numeric values in abstract; "no frontier model recovers more than a fraction of full-information performance".
- Overlap with PRAXIS: MEDIUM. Covers "acting prematurely vs asking" with penalties for over-asking. Coding only.
- Verification: abs page.

### 10. LHAW
- Title: LHAW: Controllable Underspecification for Long-Horizon Tasks
- Authors: George Pu, Michael S. Lee, Udari Madhushani Sehwag, David J. Lee, Bryan Zhu, Yash Maurya, Mohit Raghavendra, Yuan Xue, Samuel Marc Denton
- Venue/date: arXiv, v1 11 Feb 2026, v2 20 Mar 2026. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2602.10525
- Represented: 285 underspecified variants of tasks from TheAgentCompany, SWE-Bench Pro and MCP-Atlas; information removed along Goals, Constraints, Inputs, Context; variants labelled outcome-critical, divergent or benign by empirical agent trials.
- Action selection: evaluation of clarification with a simulated user, cost-sensitive.
- Recipients / workflows: No / only as inherited from source benchmarks.
- Results: a search snippet reports +31% Pass@3 for Opus 4.5 on MCP-Atlas with a simulated user; not read on the abs page.
- Overlap with PRAXIS: MEDIUM. Its "outcome-critical vs benign" labelling is the same idea as "ask only if it changes the outcome", applied to the user's spec.
- Verification: abs page; the +31% figure is snippet only.

### 11. Ambig-SWE
- Title: Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering
- Authors: Sanidhya Vijayvargiya, Xuhui Zhou, Akhila Yerukola, Maarten Sap, Graham Neubig
- Venue/date: ICLR 2026 (per arXiv comments); v1 18 Feb 2025.
- URL: https://arxiv.org/abs/2502.13069
- Represented: underspecified SWE-Bench Verified issues with a simulated user holding the full spec.
- Results: models struggle to distinguish well-specified from underspecified instructions; interaction gives gains of up to 74% over non-interactive settings.
- Overlap with PRAXIS: LOW-MEDIUM (ask-before-act baseline family).
- Verification: abs page.

### 12. tau-bench and tau2-bench
- tau-bench: "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains"; Shunyu Yao, Noah Shinn, Pedram Razavi, Karthik Narasimhan; arXiv 17 Jun 2024; https://arxiv.org/abs/2406.12045. Venue NOT VERIFIED.
- tau2-bench: "τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment"; Victor Barres, Honghua Dong, Soham Ray, Xujie Si, Karthik Narasimhan; arXiv 9 Jun 2025; https://arxiv.org/abs/2506.07982. Venue NOT VERIFIED.
- Represented: customer-service conversations between an LLM-simulated user and an agent holding API tools and written policy; tau2 adds a telecom Dec-POMDP domain where the user also acts with tools.
- Inferred: user intent through dialogue. Policies are given, not hidden.
- Action selection: function-calling agents; metric pass^k for reliability, scored by final database state.
- Recipients modelled: the user is simulated; the agent is the institution, so the "recipient-side workflow" is the agent's own policy.
- Unseen-workflow generalisation: No.
- Results: gpt-4o-class agents under 50% task success, pass^8 under 25% in retail (tau-bench abstract). tau2 abstract gives no numbers.
- Overlap with PRAXIS: LOW-MEDIUM. Standard customer-support baseline; the agent sits on the opposite side of the institution from PRAXIS's agent.
- Verification: abs pages.

### 13. SOTOPIA
- Title: SOTOPIA: Interactive Evaluation for Social Intelligence in Language Agents
- Authors: Xuhui Zhou, Hao Zhu, Leena Mathur, Ruohong Zhang, Haofei Yu, Zhengyang Qi, Louis-Philippe Morency, Yonatan Bisk, Daniel Fried, Graham Neubig, Maarten Sap
- Venue/date: arXiv v1 18 Oct 2023, v2 22 Mar 2024; comment says "Preprint". Peer-reviewed venue NOT VERIFIED on the page.
- URL: https://arxiv.org/abs/2310.11667
- Represented: role-play scenarios with characters, relationships and private social goals; SOTOPIA-Eval multi-dimension scoring.
- Recipients modelled: the counterpart is a live agent; no explicit model required.
- Institutional workflows: No (dyadic).
- Results: no numbers in abstract; GPT-4 below humans on SOTOPIA-hard goal completion.
- Overlap with PRAXIS: LOW-MEDIUM. Social goal completion, no institutions, no hidden process.
- Verification: abs page.

### 14. CRMArena-Pro
- Title: CRMArena-Pro: Holistic Assessment of LLM Agents Across Diverse Business Scenarios and Interactions
- Authors: Kung-Hsiang Huang, Akshara Prabhakar, Onkar Thorat, Divyansh Agarwal, Prafulla Kumar Choubey, Yixin Mao, Silvio Savarese, Caiming Xiong, Chien-Sheng Wu
- Venue/date: arXiv 24 May 2025. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2505.18878
- Represented: 19 expert-validated tasks over sales, service and configure-price-quote, B2B and B2C, persona-driven multi-turn, confidentiality checks.
- Results: about 58% single-turn, about 35% multi-turn; workflow execution over 83% single-turn; near-zero inherent confidentiality awareness.
- Overlap with PRAXIS: LOW-MEDIUM. Sales/support domains covered; tasks are CRM operations, not strategy under hidden recipient process.
- Verification: abs page.

### 15. Sales simulation benchmarks (group; all snippet-level)
- "Sell More, Play Less: Benchmarking LLM Realistic Selling Skill" (SalesLLM), arXiv 2604.07054: 1,805 scenarios, CustomerLM simulator; agents hallucinate unauthorised concessions to raise conversion.
- SmartSalesBench, arXiv 2610.12975: resistant buyer personas; average conversion 44.4% across baselines, best 70.7%.
- "Selling in the Wild", arXiv 2610.25461: offline benchmark plus randomised field evidence.
- "Simulated Customers Never Walk Away", arXiv 2606.20708: simulator decision fidelity vs real purchase outcomes.
- Authors, venues: NOT VERIFIED for all four.
- Overlap with PRAXIS: LOW-MEDIUM. They measure outcome (conversion) rather than task completion, in dyadic persuasion. No hidden buying-committee or procurement workflow. Important threat to validity for PRAXIS: simulated recipients are too agreeable.
- Verification: search snippets only; pages not opened.

### 16. Magentic Marketplace
- Title: Magentic Marketplace: An Open-Source Environment for Studying Agentic Markets
- Authors: Gagan Bansal, Wenyue Hua, Zezhou Huang, Adam Fourney, Amanda Swearngin, Will Epperson, Tyler Payne, Jake M. Hofman, Brendan Lucier, Chinmay Singh, Markus Mobius, Akshay Nambi, Archana Yadav, Kevin Gao, David M. Rothschild, Aleksandrs Slivkins, Daniel G. Goldstein, Hussein Mozannar, Nicole Immorlica, Maya Murad, Matthew Vogel, Subbarao Kambhampati, Eric Horvitz, Saleema Amershi
- Venue/date: arXiv 27 Oct 2025. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2510.25779
- Represented: two-sided market of assistant agents (consumers) and service agents (businesses).
- Results: frontier models approach optimal welfare only under ideal search; severe first-proposal bias giving response speed a 10-30x advantage over quality.
- Overlap with PRAXIS: MEDIUM as evidence. "Agents take the first available option rather than the best one" is exactly the affordance-over-effectiveness failure, measured at scale. No institutional workflow.
- Verification: abs page.

### 17. Policy-Invisible Violations / PhantomPolicy / Sentinel
- Title: Policy-Invisible Violations in LLM-Based Agents
- Authors: Jie Wu, Ming Gong
- Venue/date: arXiv 14 Apr 2026. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2604.12177
- Represented: organisational knowledge graph of entity attributes, contextual state and session history that the agent cannot see.
- Method: Sentinel simulates each action's effect on the organisational knowledge graph before allowing, blocking or asking for clarification. Benchmark: PhantomPolicy, eight violation categories, 600 manually reviewed traces from five frontier models.
- Results: Sentinel beats a content-only DLP baseline; specific numbers not on abs page.
- Overlap with PRAXIS: MEDIUM. "Simulate the action against a hidden organisational state before acting, ask if unclear" is structurally PRAXIS's loop, but as an external guardrail with ground-truth org state, for compliance not effectiveness.
- Verification: abs page.

### 18. Vending-Bench
- Title: Vending-Bench: A Benchmark for Long-Term Coherence of Autonomous Agents
- Authors: Axel Backlund, Lukas Petersson
- Venue/date: arXiv 20 Feb 2025. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2502.15840
- Represented: simulated vending business (inventory, orders, pricing, daily fees), over 20M tokens per run; scored by business outcome.
- Results: Claude 3.5 Sonnet and o3-mini profit in most runs; all models have derailed runs ("meltdown" loops, misread delivery schedules).
- Overlap with PRAXIS: LOW. Outcome-scored, but about long-horizon coherence.
- Verification: abs page.

### 19. WorkArena++
- Title: WorkArena++: Towards Compositional Planning and Reasoning-based Common Knowledge Work Tasks
- Authors: Léo Boisvert, Megh Thakkar, Maxime Gasse, Massimo Caccia, Thibault Le Sellier De Chezelles, Quentin Cappart, Nicolas Chapados, Alexandre Lacoste, Alexandre Drouin
- Venue/date: arXiv v1 7 Jul 2024, v2 5 Feb 2025. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2407.05291
- Represented: 682 ServiceNow knowledge-work tasks testing planning, reasoning, retrieval, contextual understanding.
- Overlap with PRAXIS: LOW. UI execution in an enterprise system; no social or hidden-process layer.
- Verification: abs page.

---

## TIER 3 — method background (world models, simulate-before-act, rule induction)

### 20. RAP
- Title: Reasoning with Language Model is Planning with World Model
- Authors: Shibo Hao, Yi Gu, Haodi Ma, Joshua Jiahua Hong, Zhen Wang, Daisy Zhe Wang, Zhiting Hu
- Venue/date: EMNLP 2023; arXiv 24 May 2023. URL: https://arxiv.org/abs/2305.14992
- Represented/inferred: LLM used both as world model (predicts next state) and as agent; MCTS over a reasoning tree with task rewards.
- Recipients / workflows: No / No. Tasks: plan generation, math, logic.
- Results: RAP on LLaMA-33B beats CoT on GPT-4 by 33% relative in a plan-generation setting.
- Overlap with PRAXIS: LOW. Generic "simulate consequences before acting" ancestor.
- Verification: abs page.

### 21. LLM-MCTS
- Title: Large Language Models as Commonsense Knowledge for Large-Scale Task Planning
- Authors: Zirui Zhao, Wee Sun Lee, David Hsu
- Venue/date: NeurIPS 2023; arXiv 23 May 2023. URL: https://arxiv.org/abs/2305.14078
- Represented: LLM commonsense world model as prior belief for MCTS, LLM policy as search heuristic; household task planning.
- Relevant claim: MDL argument that using the LLM as a world model beats using it as a policy when the world model's description is much shorter than the policy's. Useful theoretical framing for PRAXIS's low-data transfer claim.
- Overlap with PRAXIS: LOW (physical tasks).
- Verification: abs page.

### 22. WebDreamer
- Title: Is Your LLM Secretly a World Model of the Internet? Model-Based Planning for Web Agents
- Authors: Yu Gu, Kai Zhang, Yuting Ning, Boyuan Zheng, Boyu Gou, Tianci Xue, Cheng Chang, Sanjari Srivastava, Yanan Xie, Peng Qi, Huan Sun, Yu Su
- Venue/date: arXiv v1 10 Nov 2024, v2 1 Apr 2025. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2411.06559
- Represented: LLM as world model of web-page state transitions and as value function; simulate each candidate action's outcome before committing, motivated by irreversible actions.
- Results: competitive with tree search on VisualWebArena while 4-5x more efficient; Dreamer-7B comparable to GPT-4o as world model.
- Recipients / workflows: No. Predicts the next page, not what a human on the other end does.
- Overlap with PRAXIS: MEDIUM as the baseline that isolates PRAXIS's contribution. A WebDreamer-style agent would predict "application submitted" and stop. This is the cleanest contrast and should be a baseline.
- Verification: abs page.

### 23. WorldCoder
- Title: WorldCoder, a Model-Based LLM Agent: Building World Models by Writing Code and Interacting with the Environment
- Authors: Hao Tang, Darren Key, Kevin Ellis
- Venue/date: arXiv v1 19 Feb 2024, v3 20 Sep 2024. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2402.12275
- Represented: world model as a Python program fitted to interaction data under an optimism constraint; planning on the program; transfer across environments by editing code.
- Data regime: sample-efficient relative to deep RL; gridworlds and task planning.
- Overlap with PRAXIS: MEDIUM on "explicit world model learned from few interactions and transferred by editing". Physical dynamics only.
- Verification: abs page.

### 24. Hypothetical Minds
- Title: Hypothetical Minds: Scaffolding Theory of Mind for Multi-Agent Tasks with Large Language Models
- Authors: Logan Cross, Violet Xiang, Agam Bhatia, Daniel LK Yamins, Nick Haber
- Venue/date: arXiv v1 9 Jul 2024, v2 12 Dec 2024. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2407.07086
- Represented/inferred: natural-language hypotheses about other agents' strategies, scored by how well they predict observed behaviour, refined online; hierarchical planning conditioned on the best hypothesis.
- Recipients modelled: Yes (other agents' strategies). Institutional workflows: No (Melting Pot games).
- Results: outperforms LLM-agent and RL baselines on Melting Pot; no numbers in abstract.
- Overlap with PRAXIS: MEDIUM-HIGH on method. "Hypotheses about other parties, reinforced by predictive success, updated from few observations" is PRAXIS's update rule. Must be cited and used as a baseline.
- Verification: abs page.

### 25. ToM-agent
- Title: Large Language Models as Theory of Mind Aware Generative Agents with Counterfactual Reflection
- Authors: Bo Yang, Jiaxian Guo, Yusuke Iwasawa, Yutaka Matsuo
- Venue/date: arXiv 26 Jan 2025. Venue NOT VERIFIED.
- URL: https://arxiv.org/abs/2501.15355
- Represented/inferred: counterpart's beliefs, desires, intentions with separate confidence; predicts counterpart's next response; reflects on the gap between predicted and actual response.
- Overlap with PRAXIS: MEDIUM. Same predict-observe-update loop over a single person in open dialogue.
- Verification: abs page.

### 26. Hypothesis refinement and rule induction (group)
- "Phenomenal Yet Puzzling: Testing Inductive Reasoning Capabilities of Language Models with Hypothesis Refinement"; Linlu Qiu, Liwei Jiang, Ximing Lu, Melanie Sclar, Valentina Pyatkin, Chandra Bhagavatula, Bailin Wang, Yoon Kim, Yejin Choi, Nouha Dziri, Xiang Ren; ICLR 2024; https://arxiv.org/abs/2310.08559. Propose-select-refine textual rules; LMs propose well but apply their own rules poorly. Verification: abs page.
- "Doing Experiments and Revising Rules with Natural Language and Probabilistic Reasoning"; Wasu Top Piriyakulkij, Cassidy Langenfeld, Tuan Anh Le, Kevin Ellis; arXiv 8 Feb 2024 (v7 25 Oct 2024), venue NOT VERIFIED; https://arxiv.org/abs/2402.06025. LLM proposals plus Monte Carlo inference, online belief updates, information-theoretic experiment design, Zendo-style task. Verification: abs page.
- "IDEA: Enhancing the Rule Learning Ability of Large Language Model Agent through Induction, Deduction, and Abduction"; Kaiyu He, Mian Zhang, Shuo Yan, Peilin Wu, Zhiyu Zoey Chen; ACL 2025 Findings; https://arxiv.org/abs/2408.10455. RULEARN interactive hidden-rule benchmark; abduce-test-revise loop; five LLMs. Verification: abs page.
- "Toward Efficient Exploration" (LLM-based posterior sampling RL), arXiv 2504.20997; and WorldLLM, arXiv 2506.06725. Snippet only; authors/venues NOT VERIFIED.
- Overlap with PRAXIS: MEDIUM as machinery. Few-shot hidden-rule inference with explicit hypotheses and approximate Bayesian updating is established; none applies it to social or institutional rules. Qiu et al.'s induction-application gap is a direct risk: an agent may state the right workflow hypothesis and still not act on it.

---

## TIER 4 — adjacent items found during overlap searches (shallow)

- DiscernBench: "Evaluating Cooperative Discernment of LLM Agents in Institutional Settings"; Disha Sheshanarayana, Tanishka Magar; NeurIPS 2026 Workshop on Interpreting Agent Behavior; https://arxiv.org/abs/2611.28787. Comply / refuse / escalate decisions on scenarios from aviation, law-enforcement and emergency-management incident reports; eight LLMs; multi-agent deliberation raised over-escalation from 3.79% to 28.27%. 2,400 cases per a search snippet (not read on page). Overlap: MEDIUM (institutional action choice among three options, no workflow inference). Verification: abs page.
- NormAct: "Benchmarking Embodied Agents' Proactive Compliance with Unspoken Social Norms"; Shiyun Zhao, Xinwei Song, Tianyu Guo, Xiaomeng Gao, Mingyuan Liu, Xu Han, Yuanyuan Zhang, Zhenliang Zhang, Xue Feng, Bo Dai; arXiv 26 Jun 2026, venue NOT VERIFIED; https://arxiv.org/abs/2606.27826. 550 scenarios where the same goal is reachable by norm-compliant or norm-violating actions and the norm is unstated; goal achievement 67.4% vs unguided norm compliance 24.7%. Overlap: MEDIUM-HIGH on design principle (same goal, two routes, obvious one is wrong for an unstated social reason), embodied not institutional. Verification: abs page.
- "Permitted but Unauthorized: Affordance-Induced Delegated-Scope Violations in Multi-Agent LLM Systems"; Shravya Kanchi; arXiv 2 Nov 2026; https://arxiv.org/abs/2611.04086. Listing an action as available drives agents to take it: zero crossings when unlisted, 52 of 52 episodes for Claude Sonnet 4.5 when listed with incentive and payoff. Overlap: MEDIUM as causal evidence for PRAXIS's premise that availability drives action. Security framing. Verification: abs page.
- "Read and Ignore: What Self-Directed LLM Agents Do in Public Service Scenarios"; Diana Kozachek, Kinjalk Srivastava; Trustworthy AI for Good @ NeurIPS 2026; https://arxiv.org/abs/2611.15460. 2,400 trajectories, ten LLMs; agents read records in 96.9% of open-ended runs but context did not change output rate (18.7% vs 16.0%). Overlap: LOW-MEDIUM. Verification: abs page.
- "From Task Solving to Robust Real-World Adaptation in LLM Agents"; Pouya Pezeshkpour, Estevam Hruschka; arXiv 2 Feb 2026; https://arxiv.org/abs/2602.02760. Grid game with hidden rules, paid information, noise, implicit multi-stakeholder goals; five agents; rankings unstable. Overlap: LOW-MEDIUM. Verification: abs page.
- EAIR: "Interaction Risks in Enterprise LLM Multi-Agent Systems"; Yuchen Ma, Swadheen Shukla, Paulo Salem, Yue Huang, Robert Sim, Stefan Feuerriegel, Michel Galley, Jianfeng Gao; arXiv 10 Oct 2026; https://arxiv.org/abs/2610.14800. Micro-worlds with roles, policies, permissions; locally reasonable actions break organisation-wide constraints. Overlap: LOW-MEDIUM. Verification: abs page.
- "Why Are Agentic Pull Requests Merged or Rejected? An Empirical Study"; Sien Reeve O. Peralta, Fumika Hoshi, Hironori Washizaki, Naoyasu Ubayashi, Inase Kondo, Yoshiki Higo, Hiroki Mukai, Norihiro Yoshida, Kazuki Kusama, Hidetake Tanaka, Youmei Fan; MSR 2026; https://arxiv.org/abs/2605.22534. 9,799 human-reviewed agent PRs, 717 inspected; of rejections 35.7% clear agent failure, 31.2% driven by workflow constraints, 33.1% no observable rationale. Overlap: MEDIUM as real-world evidence for the open-source domain: about a third of rejections are recipient-side workflow, not code quality. Empirical study, not a benchmark. Verification: abs page.
- "Moral Mazes in the Era of LLMs" (HR Simulator); Dang Nguyen, Harvey Yiyun Fu, Peter West, Ari Holtzman, Chenhao Tan; arXiv 6 Mar 2026; https://arxiv.org/abs/2603.20231. Workplace emails judged by rubric; humans 23.5% pass, LLMs 48-54%. Overlap: LOW-MEDIUM; cautionary, LLMs beat humans on judged workplace tact. Verification: abs page.
- HANDBOOK.md: "A Benchmark for Long-Context Agentic Instruction Following", arXiv 2607.25398 (Surge AI per snippet). 65 tasks, handbooks of 20-124 pages, 824 deterministic criteria, best configuration 36.2%. Rules are written, not hidden. Authors NOT VERIFIED. Verification: snippet only.
- Era by Eon: "Benchmarking Enterprise Agents on Hidden Knowledge"; Benjamin Gruenbaum, Doron Porat, Assaf Natanzon, Roy Zavida, Chen Dinachi, Or Itzahary; arXiv 24 Sep 2026; https://arxiv.org/abs/2609.30055. Read-only QA over a generated company where answers depend on facts no document states; best agent 18 of 24; hardest template 1 of 84. Overlap: LOW-MEDIUM (hidden facts, no action). Verification: abs page.
- Recruitment items (all snippet only, authors NOT VERIFIED unless stated): MockLLM (arXiv 2405.18113, mock interviews for person-job matching); SimRPD (2601.02871, recruiter proactive dialogue); "Do Matching Mechanisms Work with LLM Agents?" (2606.03030, LLM job seekers and companies with apply/talk/accept actions); "Strategic Self-Improvement for Competitive Agents in AI Labour Markets" (2512.04988); UpBench (2511.12306, freelance work deliverables). None benchmarks an applicant-side agent choosing among channels (apply, referral, direct contact) under a hidden hiring workflow.
- Negotiation with opponent simulation (snippet only): "Online Strategic Reasoning for LLM-Based Negotiation via Opponent-Aware Monte Carlo Tree Search" (Findings of EMNLP 2026, aclanthology 2026.findings-emnlp.2277); an ICML 2026 poster "Scaling Inference-Time Computation via Opponent Simulation"; "Counterparty Modeling is Not Strategy: The Limits of LLM Negotiators" (arXiv 2605.16575). These simulate the other party's reply to candidate moves before acting. Dyadic, no institution. Details NOT VERIFIED.
- KAMI failure analysis: "How Do LLMs Fail In Agentic Scenarios?" arXiv 2512.07497. Names "premature action without grounding" as one of four failure archetypes over 900 traces. Snippet only; authors NOT VERIFIED.
- "Lookup Is Not All You Need" (NeurIPS 2026 listing, neurips.cc/virtual/2026/175732): appeared in one search as measuring whether models acquire decisive evidence before an operational decision. A dedicated follow-up search did not find the paper. NOT VERIFIED.

---

## Direct-overlap search log

| # | Query (as run) | Outcome |
|---|---|---|
| 1 | "pragmatic action selection" LLM agent | NULL. No paper uses the term. Only generic action-selection papers. |
| 2 | "practical wisdom" LLM agent benchmark arXiv | NULL. Only general agent-evaluation surveys and KAMI failure analysis (2512.07497). |
| 3 | "recipient-aware" LLM agent arXiv | NULL for PRAXIS sense. Hits are privacy/leakage (recipient-conditioned sanitisation, 2610.16039; Interlocutor Effect, 2606.09844). |
| 4 | "institutional reasoning" LLM agent arXiv | Partial. DiscernBench (2611.28787), "Governed Reasoning for Institutional AI" (2604.10658, governance substrate), Normative Modules (2405.19328). None infers recipient-side workflow. |
| 5 | downstream consequence prediction agent benchmark ... on other people | NULL for social consequences. Hits: EnvSimBench (2605.07247, environment feedback), a "ConsequenceBench" HF dataset (development preview, safety effects). |
| 6 | "second-order effects" LLM agents benchmark arXiv | NULL. Nearest: web choice-architecture bias benchmark (2509.25609), EconEvals (2503.18825). |
| 7 | hidden workflow inference agent LLM benchmark hidden organizational rules | HIT. World of Workflows (2601.22130); Policy-Invisible Violations (2604.12177); Era by Eon (2609.30055). |
| 8 | "affordance" "effectiveness" ... available action not the most effective action benchmark | Partial. "Permitted but Unauthorized" (2611.04086, availability drives action); DynAfford/ADAPT (ACL 2026, embodied). No benchmark framed as affordance vs effectiveness. |
| 9 | "strategic channel selection" agent LLM | NULL. Marketing tools and an LLM-routing paper (2610.18354). |
| 10 | job application agent benchmark LLM agents apply to jobs simulation recruiter arXiv | NULL for applicant-side strategy. MockLLM, SimRPD, UpBench, resume-screening agents only. |
| 11 | LLM agent benchmark "most obvious action" suboptimal hidden social norms ... who to contact | HIT (adjacent). NormGym (2611.08613), NormAct (2606.27826), LoSoNA (2606.14600), SCENE (2605.07823), AgentSense (2410.19346). |
| 12 | theory of mind / world model / predict how recipients respond before sending | HIT. Social World Models (2509.00559), ToM-agent (2501.15355). |
| 13 | underspecified tasks, ask clarifying questions before acting, 2025-2026 | HIT. LHAW, Ambig-SWE, ClarEval (2603.00187), HiL-Bench, "Ask Early, Ask Late, Ask Right" (2605.07937). |
| 14 | open-source contribution maintainer interaction benchmark | No benchmark. Empirical PR studies only (2605.22534, 2601.15195, 2602.02345, 2509.14745). |
| 15 | sales agent benchmark simulated customers outcome conversion | HIT. SalesLLM, SmartSalesBench, Selling in the Wild, SalesSim (2605.08334). |
| 16 | infer hidden environment rules, hypothesis refinement, Bayesian posterior sampling | HIT. 2402.06025, WorldLLM (2506.06725), IDEA (2408.10455). |
| 17 | "premature action" / fail to gather context / proactive information seeking | HIT. PATHWAYS/MIRAGE (2602.05354), KAMI (2512.07497), 2602.02760, "Read and Ignore" (2611.15460). |
| 18 | "social world model" LLM agent simulate other agents' reactions | HIT. Social World Models (2509.00559). |
| 19 | "situation model" OR "organizational world model" infer stakeholders incentives roles | NULL for exact framing. Adjacent: 2601.10102, 2608.09574, 2606.01199, EAIR. |
| 20 | task completion vs outcome, cold outreach email agent reply rate, recipient response simulation | NULL academically. Only vendor marketing pages. |
| 21 | "value of information" ask only if answer changes decision | HIT. 2601.06407 plus 2605.07937, 2606.03135, 2610.41129. |
| 22 | workplace organisational hidden rules, who to ask, escalation, held-out organisations transfer | Partial. ORGWorld (2612.04464), BankGateBench (2612.04538), DiscernBench, EAIR, SOP-Bench (2506.08119). None has hidden rules plus held-out organisations. |
| 23 | simulate recipient response to candidate actions, counterfactual, email/negotiation | Partial. Opponent-aware MCTS negotiation (EMNLP Findings 2026), ICML 2026 opponent-simulation poster, 2605.16575. Dyadic only. |
| 24 | job seeker / labour market LLM simulation | NULL for the PRAXIS task. Market-level simulations only (2606.03030, 2512.04988, 2610.14850). |
| 25 | workplace social intelligence, office politics, unwritten rules | Partial. AgentSense, Moral Mazes/HR Simulator (2603.20231), HANDBOOK.md (2607.25398). |
| 26 | "tacit knowledge" / "implicit norms" enterprise, few interactions, transfer to new organisation | HIT (weak source). Enterprise Know-How Benchmark (GitHub); 2507.03811 (tacit knowledge elicitation); 2607.03228. |
| 27 | posterior sampling LLM agent in-context latent environment inference | HIT. 2504.20997, 2302.04250, 2512.24461. |
| 28 | "situational judgment" / "social-institutional" / gatekeeper / bureaucracy agent benchmark | Partial. DiscernBench; SJT psychometrics paper (2510.22170). |

## Bottom line for PRAXIS

1. No paper found that combines all three of: (a) agent acting toward human institutions from the outside, (b) hidden recipient-side workflow that makes the obvious action ineffective, (c) transfer to unseen institutions. No recruitment, research-collaboration or OSS-contribution benchmark of this kind was found.
2. Each individual ingredient is already published:
   - hidden enterprise workflow dynamics as a world-modelling benchmark: World of Workflows;
   - hidden social rule inferred from few observations with transfer, task-success far above social-success: NormGym;
   - surface context points to the wrong action, hidden context needed: MIRAGE/PATHWAYS, NormAct;
   - explicit model of other parties and simulate-before-act: Social World Models, Hypothetical Minds, ToM-agent;
   - ask only when it changes the decision: Value of Information framework, HiL-Bench, LHAW;
   - availability drives action: "Permitted but Unauthorized", Magentic Marketplace first-proposal bias.
3. The defensible novelty is therefore narrow: recipient-side human/institutional processing as the hidden variable, effectiveness (not compliance or correctness) as the score, and cross-institution few-shot transfer. "World model + simulate + ask" as a method is not novel on its own.
4. Risk: the area is moving monthly (ORGWorld 2 Dec 2026, BankGateBench Dec 2026, NormGym Nov 2026). Re-run searches 7, 11, 22 and 26 before submission.
