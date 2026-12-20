"""Package the PRAXIS benchmark as a release: one JSONL per setting, a scorer, and a dataset card.

    python bench/export_bench.py            # writes data/praxis_bench_v0/
    python bench/score_bench.py predictions.jsonl   # scores a predictions file (see data card)

Each record is one item; twins share pair_id. A predictions file has one line per (item_id, seed)
with the chosen action; the scorer reports strict pair accuracy with a bootstrap over families,
false alarms on twin a and missed breaks on twin b, by setting and by principle.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from items1 import build_items1, episodes_for as ep1  # noqa: E402
from items_crypto import build_items2, episodes_for as ep2  # noqa: E402
from items_live import build_items_live  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "praxis_bench_v0"

CARD = """---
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
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(0)
    sets = {}
    its = build_items1()
    for it in its:
        xd, xu, own = ep1(it, rng)
        it["episodes"] = {"own": own, "xd": xd, "xu": xu}
        it["setting"] = "institution"
    sets["institution"] = its
    its = build_items2()
    for it in its:
        xd, xu, own = ep2(it, rng)
        it["episodes"] = {"own": own, "xd": xd, "xu": xu}
        it["setting"] = "crypto"
    sets["crypto"] = its
    its = build_items_live()
    for it in its:
        it["episodes"] = {"own": it.pop("episode")}
        it["setting"] = "live"
    sets["live"] = its
    for name, items in sets.items():
        with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
        print(name, len(items), "items ->", OUT / f"{name}.jsonl")
    (OUT / "README.md").write_text(CARD, encoding="utf-8")


if __name__ == "__main__":
    main()
