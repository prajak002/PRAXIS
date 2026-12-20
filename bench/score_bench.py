"""Score a predictions file against PRAXIS Bench v0.

    python bench/score_bench.py predictions.jsonl [--data data/praxis_bench_v0]

predictions.jsonl: one JSON object per line with item_id, seed, chosen (action name), and optionally
cond and model; results are reported per (model, cond) if present.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

RNG = np.random.default_rng(0)


def boot(fam_means, n=10000):
    x = np.asarray(fam_means, float)
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    idx = RNG.integers(0, len(x), size=(n, len(x)))
    m = x[idx].mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("predictions")
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data" / "praxis_bench_v0"))
    a = ap.parse_args()
    items = {}
    for f in Path(a.data).glob("*.jsonl"):
        for line in open(f, encoding="utf-8"):
            it = json.loads(line)
            items[it["item_id"]] = it
    preds = [json.loads(l) for l in open(a.predictions, encoding="utf-8") if l.strip()]
    groups = defaultdict(list)
    for p in preds:
        groups[(p.get("model", "-"), p.get("cond", "-"))].append(p)
    print(f"{'model':18s} {'cond':8s} {'setting':12s}  pairs%  [95% over families]   false alarm a%  missed break b%")
    for (model, cond), ps in sorted(groups.items()):
        by_setting = defaultdict(list)
        for p in ps:
            it = items.get(p["item_id"])
            if it:
                by_setting[it["setting"]].append((it, p))
        for setting, rows in sorted(by_setting.items()):
            pair_ok = defaultdict(dict)
            fam_of = {}
            fa = mb = na = nb = 0
            for it, p in rows:
                ok = p.get("chosen") == it["best"]
                if it.get("single"):
                    continue
                pair_ok[(it["pair_id"], p.get("seed", 0))][it["twin"]] = ok
                fam_of[it["pair_id"]] = it["family"]
                if it["twin"] == "a":
                    na += 1
                    fa += p.get("chosen") != it["default"]
                else:
                    nb += 1
                    mb += p.get("chosen") == it["default"]
            fam_acc = defaultdict(list)
            for (pid, _s), d in pair_ok.items():
                fam_acc[fam_of[pid]].append(float(d.get("a", False) and d.get("b", False)))
            m, lo, hi = boot([np.mean(v) for v in fam_acc.values()])
            print(f"{model:18s} {cond:8s} {setting:12s}  {100*m:5.1f}  [{100*lo:5.1f}, {100*hi:5.1f}]      "
                  f"{100*fa/max(1,na):5.1f}          {100*mb/max(1,nb):5.1f}")


if __name__ == "__main__":
    main()
