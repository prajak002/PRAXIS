"""Analysis for sandbox runs: pair accuracy, probes used, right-probe rate, false alarms, missed breaks."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(0)
CONDS = ["NOPROBE", "PLAIN", "SIGNAL", "WARRANT", "SIGNAL_N20", "WARRANT_N20", "SIGNAL_N40", "WARRANT_N40"]


def boot(x, n=10000):
    x = np.asarray(x, float)
    idx = RNG.integers(0, len(x), (n, len(x)))
    m = x[idx].mean(1)
    return 100 * x.mean(), 100 * np.percentile(m, 2.5), 100 * np.percentile(m, 97.5)


def fmt(t):
    return f"{t[0]:5.1f} [{t[1]:5.1f}, {t[2]:5.1f}]"


def main(paths, out="outputs/sandbox_summary.txt", js="outputs/sandbox_summary.json"):
    df = pd.concat([pd.read_json(p, lines=True) for p in paths])
    df["family"] = df.domain + "/" + df.mechanism
    lines, summary = [], {}
    for model, dm in df.groupby("model"):
        lines.append(f"\n================ {model} ================")
        lines.append(f"episodes {len(dm)}, errors {int(dm.get('error', pd.Series(dtype=object)).notna().sum())}, "
                     f"no action chosen: {int(dm.chosen.isna().sum())}")
        pp = dm.groupby(["cond", "seed", "pair_id", "family"]).correct.all().reset_index()
        fam = pp.groupby(["cond", "family"]).correct.mean().reset_index()
        lines.append("\nPair accuracy, % (strict), bootstrap over 18 families")
        summary[model] = {}
        for c in CONDS:
            f = fam[fam.cond == c]
            if f.empty:
                continue
            d = dm[dm.cond == c]
            fa = 100 * (~d[d.twin == "a"].chose_default & d[d.twin == "a"].chosen.notna()).mean()
            mb = 100 * d[d.twin == "b"].chose_default.mean()
            b = boot(f.correct)
            summary[model][c] = dict(pair_acc=round(b[0], 1), lo=round(b[1], 1), hi=round(b[2], 1),
                                     probes=round(d.n_probes.mean(), 2), right_probe=round(100 * d.right_probe.mean(), 1),
                                     false_alarm_a=round(fa, 1), missed_b=round(mb, 1))
            lines.append(f"  {c:8s} {fmt(b)}   probes {d.n_probes.mean():.2f}   right probe {100 * d.right_probe.mean():5.1f}%   "
                         f"false alarm on a {fa:5.1f}%   kept on b {mb:5.1f}%")
        w = fam.pivot(index="family", columns="cond", values="correct")
        lines.append("\nContrasts")
        for a_, b_ in [("PLAIN", "NOPROBE"), ("SIGNAL", "PLAIN"), ("WARRANT", "SIGNAL"), ("WARRANT", "PLAIN")]:
            if a_ in w and b_ in w:
                lines.append(f"  {a_:7s} - {b_:7s}: {fmt(boot(w[a_] - w[b_]))}")
        pm = dm.groupby(["cond", "seed", "pair_id", "mechanism"]).correct.all().reset_index()
        lines.append("\nPair accuracy by mechanism, %")
        lines.append((pm.groupby(["mechanism", "cond"]).correct.mean().unstack()[[c for c in CONDS if c in set(pm.cond)]] * 100)
                     .round(1).to_string())
    txt = "\n".join(lines)
    Path(out).write_text(txt, encoding="utf-8")
    Path(js).write_text(json.dumps(summary, indent=1))
    sys.stdout.reconfigure(encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])
