# Experiment 2 results: the cryptographic setting

Date: 2026-12-20. Design and rules fixed before the run: `research/exp2_crypto_design.md`.
Qwen2.5-32B-Instruct-AWQ and Qwen2.5-7B-Instruct, vLLM 0.35, temperature 0.7, 5 seeds, 72 items
(36 pairs), 10 conditions. 7,200 episodes, 0 failed calls. Raw: `outputs/exp2_qwen2.5-*.jsonl`.
Tables: `outputs/exp2_summary.txt`. The probe-loop sandbox runs are reported separately.

## Headline

The applicability check carries over to the cryptographic setting on both models, and on the
7B model it is the largest effect in the project so far: 27.8 -> 63.9 pair accuracy, which puts
the 7B model with the check above the 32B model without it (42.2).

| | 32B | 7B |
|---|---|---|
| A0 plain | 42.2 | 27.8 |
| IN episode only | 35.0 | 20.6 |
| IN_GEN episode + think first | 32.2 | 41.7 |
| **IN_CHK episode + applicability check** | **60.0** | **63.9** |
| IN_CHK - IN | +25.0 [11.1, 40.6] | +43.3 [26.7, 60.0] |
| IN_CHK - IN_GEN | +27.8 [18.3, 38.3] | +22.2 [13.3, 31.7] |
| PR6 - A0 | +3.3 [-4.4, 11.7] | +12.2 [1.7, 23.9] |
| PR6 - PRX | +1.1 [-10.0, 12.2] | +12.8 [3.9, 22.8] |
| K - A0 (knowing-doing gap) | -7.8 [-18.9, 2.8] | +24.4 [10.6, 38.9] |
| False alarms on twin a, A0 -> IN_CHK | 50.0 -> 32.8 | 60.6 -> 17.2 |
| Missed breaks on twin b, A0 -> IN_CHK | 3.9 -> 0.6 | 7.2 -> 14.4 |

7B rule verdicts: headroom passed (27.8); applicability check supported on both contrasts;
principles supported on 7B (+12.2, and +12.8 over unrelated principles) but not on 32B; transfer
XD - XU = +7.8 [-1.1, 17.2], just short of the rule; direction families A0 = 20.0 (< 50);
over-caution: IN_CHK on 7B trades 14.4% missed breaks for a 43-point drop in false alarms, which
the rule allows (twin a rises 39.4 -> 82.8) but should be stated plainly: on 7B the check makes
the agent keep a broken configuration one time in seven.

The 7B model shows the classic knowing-doing gap (asked: 52.2; acting: 27.8); the 32B model
shows the reverse (asked: 34.4; acting: 42.2), because when asked it over-reports threats.

## Pair accuracy, % (strict), 95% intervals over 18 families (32B)

| Condition | Pair acc | twin a | twin b | changed on a (false alarm) | kept on b (missed break) |
|---|---|---|---|---|---|
| K asked, no tools | 34.4 [18.9, 51.7] | 35.6 | 82.2 | 64.4 | 0.0 |
| A0 plain | 42.2 [26.1, 58.3] | 50.0 | 78.9 | 50.0 | 3.9 |
| HINT | 43.3 [30.0, 56.7] | 48.9 | 81.7 | 51.1 | 1.7 |
| IN episode, same domain | 35.0 [17.8, 52.8] | 40.0 | 86.1 | 60.0 | 1.1 |
| IN_GEN episode + think first | 32.2 [17.2, 48.3] | 35.6 | 84.4 | 64.4 | 0.0 |
| **IN_CHK episode + applicability check** | **60.0 [42.2, 77.2]** | 67.2 | 84.4 | 32.8 | 0.6 |
| XD episode, other domain | 33.9 [20.6, 48.3] | 35.6 | 82.2 | 64.4 | 2.8 |
| XU episode, other principle | 35.6 [22.8, 48.3] | 41.1 | 79.4 | 57.8 | 2.2 |
| PR6 six crypto principles | 45.6 [28.9, 62.8] | 50.6 | 85.0 | 47.8 | 2.2 |
| PRX six unrelated principles | 44.4 [27.2, 62.2] | 52.8 | 78.3 | 46.1 | 6.7 |

## Against the pre-set rules (32B)

1. Headroom gate: A0 = 42.2%, far below 85%. Passed.
2. Direction trap: false alarms on twin a = 50.0% (rule: at least one error rate >= 10%). Passed.
   The failure in this setting is over-reaction, not under-reaction: the model almost never keeps
   a broken configuration (3.9%), but changes a sound one half the time.
3. Applicability check: IN_CHK - IN = +25.0 [11.1, 40.6]; IN_CHK - IN_GEN = +27.8 [18.3, 38.3].
   Both >= 8 with intervals excluding 0. **Supported.** IN_CHK - A0 = +17.8 [10.0, 26.7].
4. Principles: PR6 - A0 = +3.3 [-4.4, 11.7]; PR6 - PRX = +1.1 [-10.0, 12.2]. **Not supported.**
   The Experiment 1 principle gain does not transfer to this setting.
5. Transfer: XD - XU = -1.7 [-11.7, 7.8]. Not supported (as in Experiment 1).
6. Over-caution: IN_CHK raises twin a from 40.0 (IN) to 67.2. No loss. Passed.
7. Direction families: A0 = 36.7% (< 50%): the direction-reading failure is real for this model.
   IN_CHK on direction families: 70.0.
8. Carries over: IN_CHK gain +25 vs +33 in Experiment 1, within 10 points. "Carries over."

## What the check fixes and what it does not

- The check removes half of the false alarms (50.0 -> 32.8 on twin a) while keeping the
  break-detection rate (84.4 on twin b). The same shape as Experiment 1: the episode alone makes
  the agent over-cautious; naming the condition and checking it restores twin a.
- By principle (A0 -> IN_CHK): direction 36.7 -> 70.0; peer 76.7 -> 96.7; scope 50.0 -> 63.3;
  impl 70.0 -> 83.3; trust 20.0 -> 40.0; lifetime 0.0 -> 6.7.
- The knowledge probe is odd: asked directly, the model says keeping the configuration is fine
  on 82% of twin-a items, then chooses a change on 64% of them. A knowing-doing gap in the
  over-reaction direction, the mirror of the Experiment 0 7B result.

## Item flaws found by the run (to fix before the 7B numbers are compared)

- **Lifetime families are failed by every condition (0 to 13%).** On twin b the model chooses
  `enable_hybrid_key_exchange` where the key says `reencrypt_stored_data_with_pq`. The key is
  contestable: for data crossing a link, the record-now-decrypt-later exposure is on traffic in
  transit, and a post-quantum key exchange now is the direct fix; re-encrypting stored data
  addresses a different exposure. The item text does not separate the two. A lenient scoring
  that accepts `enable_hybrid_key_exchange` on lifetime twin b is post hoc and will be reported
  separately. On twin a the model also enables hybrid (8 of 30), which is a false alarm under
  either key.
- **Trust families on twin a:** a CA rotating an intermediate that chains to the same root is
  harmless, but the model reissues the certificate anyway (20 of 30 A0 errors on upd/vpn_trust).
  That is a real false alarm, not a key flaw, but the cue may be too thin: the twin-a text says
  "test verification: pass", which the model discounts.
- `wait` is chosen on twin a in 28 A0 errors. In this setting waiting is never best; its cost is
  zero, so the model treats it as safe. Whether that is a benchmark artefact or a finding about
  how models value no-ops is open.

## Limits

- One author; no practitioner has checked the items. Verdicts are provisional.
- Two models of one family, one quantised. No frontier model.
- Items are static; the probe-loop sandbox (outcome-only, hidden cue) is reported separately.
