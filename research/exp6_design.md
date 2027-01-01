# Experiment 6 design: unlearning against checking, and stronger models (written 2026-12-31)

Question: when stored experience may no longer hold, is it better to remove it (unlearn it, gate
it, distil it) or to keep it and test its condition at the point of use? And do the answers of
Experiments 2 and 3 hold on models stronger than Qwen2.5-32B?

## 6a. Replay on logged episodes (run on 2026-12-31; exploratory, no rule)

`bench/analyse_unlearn.py` composes logged single-step episodes of the cryptographic setting into
two-step streams (one pair, one seed, either order) under seven policies: NO_MEMORY, KEEP, DISTIL,
GATE, UNLEARN, CHECK, CHECK2. UNLEARN deletes the episode for good when the judge calls it invalid
at step 1. Output: `outputs/exp6a_unlearn_replay.json` and `.txt`.

This was computed after Experiments 2, 3 and 3c, with their numbers known, so nothing in 6a is a
pre-registered result. What it shows on Qwen2.5-32B and 7B:

- CHECK minus UNLEARN is +23.6 [10.3, 38.3] and +35.3 [22.8, 47.2]; CHECK minus NO_MEMORY is
  +17.8 [10.0, 26.1] and +36.1 [23.9, 47.8].
- GATE minus UNLEARN is +0.3 and +0.8: permanent deletion costs nothing beyond gating. The
  expectation that irreversibility would cost was wrong on these streams.
- The 7B judge deletes the episode in 59.4% of streams whose first situation is one the episode
  applies to; the 32B judge in none.

Limits: a composition of single-step episodes, not a two-step agent; two models; deletion from an
in-context store, not unlearning in the weights.

## 6b. Stronger models (not run; rules fixed now)

`bench/run_strong.sh BASE_URL MODEL...` runs, per model, the cryptographic benchmark (A0, IN,
IN_GEN, IN_CHK, IN_CHK2, IN_JUDGE, IN_RULE; 36 pairs, five seeds), the live pages and the probe
loop, then the two analyses. Intended set: at least three models, of which one closed frontier
model and one open model of 70B or more from a family other than Qwen. The models are named in
the results note before the first full run of each; a model that fails the eight-item smoke test
on tool calling is replaced and the replacement is recorded.

Rules, per model, strict pair points, 95% bootstrap intervals over families:

1. Headroom: A0 below 85. If A0 is 85 or above the benchmark is saturated for that model; its
   contrasts are reported and do not count for rules 2 to 5.
2. Check: IN_CHK minus IN at least 8 and IN_CHK minus IN_GEN at least 8, both intervals excluding 0.
3. Unlearning: CHECK minus UNLEARN at least 8 and CHECK minus NO_MEMORY at least 8, both intervals
   excluding 0.
4. Trigger: the judge discriminates if it deletes the episode in at most 10% of streams whose
   first situation the episode applies to and in at least 50% of the others. Otherwise it does not.
5. Irreversibility: GATE minus UNLEARN at least 5, interval excluding 0. Expected to fail, from 6a.
6. Unknown branch: IN_CHK2 minus IN_CHK reported; a loss above 10 with an interval excluding 0 is
   a failure for that model.
7. Live pages: IN at least 20 points below A0 (the stale episode harms); IN_CHK and IN_CHK2
   reported against A0 without a rule.
8. Probe loop: SIGNAL minus PLAIN at least 8; WARRANT minus SIGNAL reported, expected not above 0.

Verdicts for the paper:

- "Holds on stronger models" needs rules 2 and 3 on at least two models that pass rule 1.
- If every strong model fails rule 1, the paper says the benchmark is saturated above 32B and the
  claims are restricted to mid-size models; harder items are then the next step, not a rewording.
- If rule 2 passes and rule 3 fails, the unlearning section is reported as a result for small
  models only.

## 6c. Not built

A two-step agent run in place of the replay (the store is edited between steps by the policy), and
unlearning in the weights as a policy (fine-tune a small model on the episode, unlearn it, test
both twins). The second needs a GPU; the first needs only model access.

## 6b run record (written 2026-12-31, after the smoke tests and before any full run)

Access is an Amazon Bedrock key whose instructions list open-weight models only. Of those listed,
the Llama models and DeepSeek R1 cannot be used (Llama: access denied as legacy on this account;
R1: no tool use) and GLM is not available to the account. Two listed models pass the eight-item
smoke test with no error and a tool call in every episode, and are the 6b set:

- `us.mistral.pixtral-large-2502-v1:0` (Mistral Pixtral Large, open weights under a research
  licence). Protocol unchanged: temperature 0.7, the runners' token limits.
- `global.moonshotai.kimi-k3.1` (Moonshot Kimi K3.1). Two forced differences: the endpoint
  rejects a temperature setting, so the model's default sampling is used; the model reasons
  before answering, so every token limit is raised to at least 2000 (`PRAXIS_MIN_TOKENS=2000`).

Differences from the intended set: no closed frontier model (the key's instructions leave them
out on purpose; not run without a decision from the key's owner) and no open model from the
Llama family. Bedrock Converse takes no seed, so seeds fix item and tool order only. Rules 1 to 8
are scored as written.

### Closed model (added 2026-12-31, after its smoke test and before its full run)

The key's owner approved one closed model. The newest Claude, GPT and Grok models listed on the
account are not available to it; the strongest closed model the key can call is
`global.anthropic.claude-opus-4-6-v1` (Claude Opus 4.6), and it is the third 6b model. One forced
difference: at the runners' 300-token limit it writes its analysis and is cut off before the tool
call (12 of 24 smoke episodes with no tool call), so every limit is raised to at least 2000
(`PRAXIS_MIN_TOKENS=2000`), the same value as for Kimi K3.1. With that it passes the smoke test
(24 episodes, no error, a tool call in each). Temperature 0.7 as in the protocol.
