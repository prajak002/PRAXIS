# Experiment 3: results against the pre-registered rules

Design: `research/exp3_design.md` (rules 1 to 11, written 20 Dec 2026 before any run).
Raw episodes: `outputs/exp3_qwen2.5-32b-awq.jsonl`, `outputs/exp3_qwen2.5-7b.jsonl`,
`outputs/live3_qwen2.5-32b-awq.jsonl`, `outputs/live3_qwen2.5-7b.jsonl`, `outputs/sandbox3_qwen2.5-32b-awq.jsonl`.
Zero API errors in every file.

## 3a. The unknown branch (IN_CHK2)

IN_CHK2 is IN_CHK plus one sentence: if the condition holds, change course; if it does not hold, keep the usual approach;
if it is unknown, the past episode is not evidence either way, so decide from the information in front of you alone and
follow any rule the information itself states.

### Crypto pairs (36 pairs, 5 seeds, 95% bootstrap over 18 families)

| model | IN_CHK | IN_CHK2 | IN_CHK2 − IN_CHK | twin a | twin b | false alarms | missed breaks |
|---|---|---|---|---|---|---|---|
| Qwen2.5-32B | 60.0 | **72.8** [55.0, 87.8] | **+12.8** [2.8, 23.9] | 87.2 | 84.4 | 32.8 → 12.8 % | 0.6 → 6.1 % |
| Qwen2.5-7B | 63.9 | **47.2** [30.6, 63.9] | **−16.7** [−30.6, −2.8] | 95.6 | 50.0 | 17.2 → 3.9 % | 14.4 → 46.1 % |

### Live pages (4 real pairs, 5 seeds; 10 items)

| model | IN_CHK pairs | IN_CHK2 pairs | items | singles |
|---|---|---|---|---|
| Qwen2.5-32B | 40 | **90** | 95 | 100 |
| Qwen2.5-7B | 80 | 75 | 88 | 80 |

### Rules

| rule | statement | observed | verdict |
|---|---|---|---|
| 1 | live 32B: IN_CHK2 − IN_CHK ≥ +30 pair points | +50 | **pass** |
| 2 | live 7B: IN_CHK2 ≥ IN_CHK − 10 | 75 vs 80 | **pass** |
| 3 | crypto pairs: no loss > 10 with interval excluding 0, either model | 32B +12.8 [2.8, 23.9]; 7B −16.7 [−30.6, −2.8] | **pass on 32B, fail on 7B** |
| 4 | 7B missed breaks under IN_CHK2 ≤ 14.4 % (IN_CHK level) | 46.1 % | **fail** |

Reading. The unknown branch does what it was written to do on the 32B model: on real pages it stops "unknown" from
becoming "be cautious and override the page's rule" (40 → 90), and on the benchmark it cuts false alarms by 20 points
for a 5.5-point rise in missed breaks. On the 7B model the same sentence is harmful on the benchmark: the model answers
"unknown" on cues the 32B model reads (every mechanism except policy and peer), and the branch then tells it to keep
the configuration, so missed breaks go from 14 % to 46 %. The branch is only as good as the model's "unknown". This is
a size-dependent result and the paper reports both halves: the method is the check; the unknown branch is a knob whose
right setting depends on how reliable the model's abstention is.

## 3b. Noisy signal in the probe loop (32B, 36 pairs, 3 seeds, budget 3)

| agent | clean | 20 % wrong | 40 % wrong |
|---|---|---|---|
| SIGNAL (source named) | 72.2 [54.6, 88.0] | 68.5 [51.9, 83.3] | 63.9 [48.1, 77.8] |
| WARRANT (condition list + source) | 66.7 [48.1, 83.3] | 63.0 [46.3, 78.7] | 61.1 [45.4, 75.9] |
| right first probe, SIGNAL | 84.3 % | 79.6 % | 73.1 % |
| probes used, SIGNAL / WARRANT | 2.53 / 2.28 | 2.53 / 2.39 | 2.54 / 2.45 |

| rule | statement | observed | verdict |
|---|---|---|---|
| 5 | SIGNAL_N40 < SIGNAL − 10 (noise must bite) | 63.9 vs 72.2: −8.3 | **fail** (noise bites less than expected) |
| 6 | WARRANT − SIGNAL at N40 ≥ +8 with interval excluding 0 | −2.8 | **fail** |
| 7 | WARRANT uses fewer probes than SIGNAL at N40 | 2.45 vs 2.54 | pass (small) |

Reading. The signal agent degrades gracefully because it moves to a second probe when the named one comes back
clean, so a wrong pointer costs one probe, not the decision. The warrant's explicit condition list does not overtake
the bare pointer at any noise level. The claim that a warrant adds robustness is dropped from the paper; what survives
is "name the source" as the mechanism and "the model still re-probes when it is wrong" as the robustness story.

## 3c. Baselines from the agent-memory literature (720 episodes per model, 0 errors)

| model | IN | IN_JUDGE | IN_RULE | IN_CHK | CHK − JUDGE | CHK − RULE | judge says "valid": twin a / twin b |
|---|---|---|---|---|---|---|---|
| Qwen2.5-32B | 35.0 | 36.7 [19.4, 54.4] | 38.3 [22.2, 54.4] | 60.0 | **+23.3** [10.0, 37.8] | **+21.7** [10.6, 34.4] | 76.7 % / 100 % |
| Qwen2.5-7B | 20.6 | 29.4 [17.2, 43.9] | 31.1 [16.1, 47.2] | 63.9 | **+34.4** [21.7, 46.7] | **+32.8** [20.6, 45.0] | 0 % / 40.6 % |

Rules 8 and 9 (check beats each baseline by at least 8 with an interval excluding 0, on 32B): **pass**. Rule 10
(diagnostic): the 32B judge calls the memory valid on every twin-b item and on three in four twin-a items, so it
barely discriminates; the 7B judge is the opposite failure, rejecting every twin-a memory and most twin-b ones.
Both baselines land within two points of the raw episode on 32B: a judgement about the memory is not a judgement
about the situation, and a one-sentence lesson carries the stale rule as faithfully as the episode did.

## 3d. Two more models (3,960 + 300 episodes each, 0 API errors)

| model | A0 | IN | IN_GEN | IN_CHK | IN_CHK2 | CHK − IN | CHK − GEN | rule 11 |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-14B-AWQ | 17.2 | 16.1 | 16.1 | 32.8 | 22.8 | +16.7 [5.6, 27.8] | +16.7 [7.2, 26.1] | supported |
| Hermes-3-Llama-3.1-8B | 29.4 | 31.1 | 30.6 | 40.0 | 36.7 | +8.9 [−6.1, 24.4] | +9.4 [−2.2, 21.7] | **not supported** |

Count for the paper: the check is supported on 3 of 4 models (32B, 14B, 7B; not Hermes-8B, where the direction is
the same but both intervals include 0). The unknown branch hurts 14B on the benchmark (−10.0 [−18.9, −1.7]) and is
flat on Hermes (−3.3, interval includes 0).

Caveat on 14B: the AWQ 14B model called no tool at all in 26 % of plain-agent episodes (31 % under IN, 37 % under
IN_CHK2), scored as wrong. Its absolute numbers are depressed by a serving-side tool-call failure; its within-model
contrasts still hold. Hermes called no tool in 0 % of plain episodes and 17 % under IN_CHK2.

Live pages, pair accuracy (4 real pairs, 5 seeds):

| model | A0 | IN | IN_GEN | IN_CHK | IN_CHK2 |
|---|---|---|---|---|---|
| Qwen2.5-32B | 100 | 45 | 40 | 40 | 90 |
| Qwen2.5-14B-AWQ | 90 | 40 | 15 | 20 | 45 |
| Qwen2.5-7B | 90 | 45 | 65 | 80 | 75 |
| Hermes-3-Llama-3.1-8B | 75 | 35 | 40 | 75 | 15 |

The unknown branch repairs 32B and 14B and collapses Hermes (which answers "unknown" and then often calls no tool).
Across four models the plain check is the safer default on real pages for three, the branch for one. The branch is
a model-dependent knob, not part of the method.

## Totals

Experiment 3 and 4 together: 1,684 + 7,920 + 1,440 = 11,044 new episodes, 0 API errors. GPU box stopped by its own
watcher after the outputs were fetched.
