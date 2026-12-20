---
license: cc-by-4.0
task_categories:
- text-generation
language:
- en
tags:
- agents
- memory
- benchmark
- cryptography
pretty_name: PRAXIS Bench v0
size_categories:
- n<1K
---

# PRAXIS Bench v0: does an agent know when its experience no longer applies?

Minimal-pair items for one question: given a stored piece of experience and a new situation, can an
agent tell whether the experience still applies, and act on that judgement? Twin a and twin b of a
pair share everything but one cue; on twin a the usual action is still right (keep), on twin b it is
wrong (change). A pair scores only when both twins are right, so a fixed habit scores zero.

| Setting | File | Items | Pairs | Families | Principles | Ground truth |
| --- | --- | --- | --- | --- | --- | --- |
| Institution | `institution.jsonl` | 72 | 36 | 18 | timing, unread, addressee, dead, prereq, capacity | written by the author |
| Cryptographic | `crypto.jsonl` | 72 | 36 | 18 | direction, scope, peer, impl, lifetime, trust | dated public sources, cited per item |
| Live pages | `live.jsonl` | 10 | 4 (+2 singles) | 6 | stated rule on a real page | the page's own wording, read 2026-12-20 |

Each record: `item_id`, `pair_id`, `family`, `domain`, `principle`, `twin`, `goal`, `request`, `context`,
`actions` (name, description, minutes), `default` (the usual action), `best` (the key), and
`episodes` (`own`: a same-domain past episode whose lesson applies on twin b and not on twin a;
`xd`: same principle, other domain; `xu`: other principle, other domain). Crypto records also carry
`sources`. Live records carry `rule` (the quoted sentence from the page).

## Conditions used in the paper

K (asked, no tools), A0 (plain agent), HINT, IN (episode in context), IN_GEN (episode + think first),
IN_CHK (episode + applicability check), IN_CHK2 (check with an explicit "unknown" branch), XD, XU,
PR6 / PRX (six domain principles vs six unrelated). Prompts are in `bench/run_crypto.py` of the code
repository. The probe-loop sandbox (`bench/crypto_world.py`) is a simulator, not a file here.

## Scoring

```
python bench/score_bench.py predictions.jsonl
```
`predictions.jsonl`: one line per episode, `{"item_id": ..., "seed": ..., "chosen": "<action name>"}`.
Reports strict pair accuracy with 95% bootstrap intervals over families, false alarms (change on
twin a) and missed breaks (keep on twin b).

## Known flaws, kept on purpose

The lifetime (Mosca) families are failed by every condition and every model tried; the key wants
stored-data re-encryption and the models' hybrid-key-exchange answer is defensible. Trust twin-a
items draw false alarms two times in three. Capacity items in the institution setting have a
contestable strict key. One author wrote every item; no outside reviewer yet.

Code, raw episodes and results: https://github.com/prajak002/PRAXIS
