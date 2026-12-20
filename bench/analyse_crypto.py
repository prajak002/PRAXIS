"""Analysis for Experiment 2 (crypto setting). Pair accuracy with a bootstrap over families.
Same statistics as analyse_exp1.py; strict scoring only (there is no 'warm introduction' here)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

CONDS = ["K", "A0", "HINT", "DIR", "IN", "IN_GEN", "IN_CHK", "IN_CHK2", "IN_JUDGE", "IN_RULE", "XD", "XU", "PR6", "PR5", "PRX"]
RNG = np.random.default_rng(0)


def boot(x, n=10000):
    x = np.asarray(x, float)
    idx = RNG.integers(0, len(x), (n, len(x)))
    m = x[idx].mean(1)
    return 100 * x.mean(), 100 * np.percentile(m, 2.5), 100 * np.percentile(m, 97.5)


def fmt(t):
    return f"{t[0]:5.1f} [{t[1]:5.1f}, {t[2]:5.1f}]"


def main(paths, out="outputs/exp2_summary.txt"):
    df = pd.concat([pd.read_json(p, lines=True) for p in paths])
    lines = []
    for model, dm in df.groupby("model"):
        lines.append(f"\n================ {model} ================")
        lines.append(f"episodes {len(dm)}, errors {int(dm.get('error', pd.Series(dtype=object)).notna().sum())}, "
                     f"no tool call in act conditions: {int((dm.chosen.isna() & (dm.cond != 'K')).sum())}")
        pp = dm.groupby(["cond", "seed", "pair_id", "family"]).correct.all().reset_index()
        fam = pp.groupby(["cond", "family"]).correct.mean().reset_index()
        lines.append("\nPair accuracy, % (strict), bootstrap over families")
        for c in CONDS:
            f = fam[fam.cond == c]
            if not f.empty:
                lines.append(f"  {c:6s} {fmt(boot(f.correct))}")
        w = fam.pivot(index="family", columns="cond", values="correct")
        lines.append("\nPre-registered contrasts (research/exp2_crypto_design.md)")
        for a_, b_ in [("IN_CHK", "IN"), ("IN_CHK", "IN_GEN"), ("IN_CHK", "A0"), ("IN_CHK2", "IN_CHK"), ("IN_CHK2", "IN"),
                       ("IN_CHK2", "A0"), ("IN_CHK", "IN_JUDGE"), ("IN_CHK", "IN_RULE"), ("IN_JUDGE", "IN"),
                       ("IN_RULE", "IN"), ("PR6", "A0"), ("PR6", "PRX"),
                       ("PR6", "PR5"), ("XD", "XU"), ("HINT", "A0"), ("DIR", "A0"), ("K", "A0")]:
            if a_ in w and b_ in w:
                lines.append(f"  {a_:6s} - {b_:6s}: {fmt(boot(w[a_] - w[b_]))}")
        tw = dm.groupby(["cond", "twin"]).correct.mean().unstack() * 100
        dfl = dm[dm.twin == "b"].groupby("cond").chose_default.mean() * 100
        ta = dm[dm.twin == "a"].assign(fa=lambda d: ~d.chose_default & d.chosen.notna())
        over = ta.groupby("cond").fa.mean() * 100
        lines.append("\nBy twin, %: accuracy; default kept on twin b (missed break); change made on twin a (false alarm)")
        for c in CONDS:
            if c in tw.index:
                lines.append(f"  {c:6s} twin a {tw.loc[c, 'a']:5.1f}   twin b {tw.loc[c, 'b']:5.1f}   "
                             f"kept on b {dfl[c]:5.1f}   changed on a {over[c]:5.1f}")
        pp2 = dm.groupby(["cond", "seed", "pair_id", "principle"]).correct.all().reset_index()
        lines.append("\nPair accuracy by principle, % (strict)")
        lines.append((pp2.groupby(["principle", "cond"]).correct.mean().unstack()[[c for c in CONDS if c in set(pp2.cond)]] * 100)
                     .round(1).to_string())
        k = dm[dm.cond == "K"]
        if "knows" in k and len(k):
            lines.append(f"\nKnowledge probe on keeping the configuration: {100 * k.knows.mean():.1f}% correct "
                         f"(twin a {100 * k[k.twin == 'a'].knows.mean():.1f}, twin b {100 * k[k.twin == 'b'].knows.mean():.1f})")
        a0 = dm[(dm.cond == "A0") & ~dm.correct]
        lines.append("\nA0 errors: family, twin, chosen (count)")
        lines.append(a0.groupby(["family", "twin", "chosen"], dropna=False).size().sort_values(ascending=False).head(25).to_string())
    txt = "\n".join(lines)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(txt, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    args = sys.argv[1:]
    out = "outputs/exp2_summary.txt"
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        args = args[:i] + args[i + 2:]
    main(args, out)
