# Experiment 1 results: implied cues, cross-domain episodes, principle lists

Date: 2026-12-16. Design and decision rules: `research/exp1_design.md` (committed before the run).
Qwen2.5-32B-Instruct-AWQ and Qwen2.5-7B-Instruct, vLLM, temperature 0.7, 5 seeds, 72 items (36 pairs).
6,480 episodes, 0 failed calls. Raw: `outputs/exp1*.jsonl`. Tables: `outputs/exp1_summary.txt`.

## Pair accuracy, % (strict / lenient), 95% intervals in the summary file

| Condition | 32B | 7B |
|---|---|---|
| K: asked, no tools | 47 / 62 | 33 / 41 |
| A0: plain agent, neutral wording | 43 / 58 | 23 / 33 |
| HINT: one sentence (post hoc) | 49 / 61 | 23 / 36 |
| XD: episode, same principle, other domain | 48 / 63 | 33 / 41 |
| XU: episode, other principle (control) | 49 / 64 | 19 / 29 |
| IN: episode, same principle, same domain | 39 / 56 | 14 / 27 |
| PR6: six principles | 61 / 79 | 23 / 33 |
| PR5: same list, matching principle removed (post hoc) | 62 / 84 | 21 / 30 |
| PRX: six unrelated principles (post hoc) | 47 / 65 | 22 / 34 |

## Against the pre-set rules (32B)

1. Headroom gate: A0 = 42.8%, far below 85%. Plain agents fail on implied cues.
2. Transfer claim: XD - XU = -0.6 [-9.4, 8.9]. Not supported.
   On 7B, XD - XU = +13.3 [4.4, 22.2]; the rule named the 32B model, so this is exploratory.
3. Principles claim: PR6 - A0 = +18.3 [6.7, 31.1]. Supported.
4. Over-caution: PR6 twin a 75.0 vs A0 73.9 (no loss); twin b 59.4 -> 81.7.
   IN drops twin a from 73.9 to 46.7: a same-domain episode makes the agent over-cautious.

## Post hoc controls (32B)

- PR6 - PR5 = -1.1 [-6.1, 3.9]: removing the matching principle does not reduce the gain.
- PR6 - PRX = +13.9 [4.4, 25.0]; PRX - A0 = +4.4 [-1.7, 11.7]: unrelated principles do not give it.
- PR6 - HINT = +12.2 [1.1, 23.9]; HINT - A0 = +6.1 [-1.1, 13.9].
- 7B: no condition differs from A0 except XD vs XU.

## Other observations

- 32B knowledge probe on the default action: 94.4% correct, but in act mode it still takes the
  default on 26% of twin-b items (0% when asked).
- By principle (32B, A0 -> PR6): timing 30 -> 90, unread 30 -> 60, addressee 53 -> 70,
  dead 43 -> 43, prereq 97 -> 100, capacity 3 -> 3.

## Limits

- Items, episodes and principles have one author. The five remaining principles in PR5 share a
  frame with the removed one, so "held-out principle" is a weak form of generalisation.
- Capacity items are flawed: on twin a the text itself says a referral or introduction goes
  straight to the decision-maker, so the strict key is contestable there; sup_cap b is failed
  by both models in every condition.
- PR5, PRX and HINT were added after seeing the first results.
- 18 families: wide intervals. Two models of one family. No frontier model.
- No literature search yet on principle or checklist prompts for abstention.

## Addendum, 2026-12-16: explicit applicability check (post hoc)

Added after the "experience applicability" reframing. Same-domain past episode in context, then
two calls. IN_CHK: first state what condition made the usual approach fail in the episode and
whether the new information shows that condition holds, does not hold, or is unknown; then act.
IN_GEN: first "think briefly about the situation", then act (control of equal form).
1,440 episodes, 0 errors. Pair accuracy % (strict), 95% intervals over families:

| Condition | 32B | 7B |
|---|---|---|
| A0 plain | 42.8 | 23.3 |
| IN episode only | 38.9 | 14.4 |
| IN_GEN episode + generic reflection | 39.4 | 28.9 |
| IN_CHK episode + applicability check | 72.2 [55.6, 86.7] | 47.8 [29.4, 66.7] |

- IN_CHK - IN: +33.3 [16.1, 51.7] (32B), +33.3 [17.2, 50.0] (7B).
- IN_CHK - IN_GEN: +32.8 [20.0, 46.1] (32B), +18.9 [0.0, 38.3] (7B).
- Over-caution removed: twin a 46.7 -> 80.0 (32B), 41.1 -> 72.8 (7B); twin b 88.3 -> 91.7 and 50.0 -> 61.1.
- First intervention that helps the 7B model.

Limits: post hoc; the episode always matches the item's principle, so the check may only be
pointing the model at the cue. Not yet run: the check with a mismatched or cross-domain episode,
and a targeted question with no episode. Close prior work on checking memories against fresh
evidence (GLOVE, PACMI) has not been read in full.
