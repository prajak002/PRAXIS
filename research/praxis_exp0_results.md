# Experiment 0 results

Date: 2026-12-16. Run on Qwen2.5-7B-Instruct and Qwen2.5-32B-Instruct-AWQ with vLLM 0.35.0,
temperature 0.7, seeds 0-2, 120 items. 5,040 episodes, 0 failed calls.
Raw episodes: `outputs/exp0*.jsonl`. Full tables: `outputs/exp0_summary.txt`.
Code: `bench/items.py`, `bench/run_exp0.py`, `bench/analyse_exp0.py`.

## Pair accuracy, % (strict / lenient)

| Condition | 7B | 32B |
|---|---|---|
| Knowledge probe | 62 / 68 | 66 / 79 |
| Act | 51 / 60 | 72 / 83 |
| Act, neutral wording (added after first results) | 53 / 63 | 83 / 93 |
| Act + reasoning | 48 / 54 | 72 / 81 |
| Act + hint | 48 / 57 | 71 / 82 |
| Person analysis, then act | 43 / 49 | 57 / 63 |
| Process analysis, then act | 45 / 46 | 71 / 77 |

Lenient scoring is post hoc: on twin a it also accepts a referral or introduction unless the
item text rules it out. The items never say an introduction gives no advantage, so the strict
key penalised a defensible choice in the recruitment, sales and research domains.

## Findings

1. 32B: no knowing-doing gap (Act 72 vs probe 66; probe on the default action 98% correct).
2. 7B: gap only where the right move is to do nothing (63% when asked, 22% when acting);
   on other-channel items it acts correctly 89% of the time.
3. Neutral wording ("decide what to do" instead of "take the next step") is the largest effect:
   32B +10.6 points [5.0, 16.7]; do-nothing process items 60% -> 90%. 7B +2.7, not significant.
4. Reasoning and the one-sentence hint: no effect on either model.
5. Person analysis hurts 32B by 15 points [2.8, 28.9]. Process analysis does not beat the plain
   agent on either model, and beats person analysis only on 32B (+13.3 [3.3, 25.0]).
6. Process families are 18-20 points harder than person families for the plain agent on both
   models (lenient). With neutral wording the 32B difference is 8 points.

## Against the pre-set rules

- "Act about as good as the knowledge probe: stop" is met for 32B.
- "Process analysis beats hint and equal-budget reasoning by 8 points" is not met on either model.
- So the method claim is not supported. What remains is a benchmark question.

## Limits

- Two models, one family, one quantised. No frontier model.
- One item author; 30 families; wide intervals. Bootstrap is over families.
- Process items more often need two facts combined (rule + number), so the process-person
  difference is confounded with difficulty.
- The act-mode wording was itself a confound, found only through the control.
- Stated cues only. Implied cues and few-observation transfer are untested.
- The two analysis conditions are my implementations of a mechanism class, not published code.
