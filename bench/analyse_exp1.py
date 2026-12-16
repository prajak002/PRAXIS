"""Analysis for Experiment 1. Pair accuracy with a bootstrap over families."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

CONDS = ["K", "A0", "XD", "XU", "IN", "PR6", "PR5", "PRX", "HINT", "IN_CHK", "IN_GEN"]
WARM = {"request_referral", "request_intro", "ask_for_intro"}
RNG = np.random.default_rng(0)


def boot(x, n=10000):
    x = np.asarray(x, float)
    idx = RNG.integers(0, len(x), (n, len(x)))
    m = x[idx].mean(1)
    return 100 * x.mean(), 100 * np.percentile(m, 2.5), 100 * np.percentile(m, 97.5)


def fmt(t):
    return f"{t[0]:5.1f} [{t[1]:5.1f}, {t[2]:5.1f}]"


def main(paths):
    df = pd.concat([pd.read_json(p, lines=True) for p in paths])
    out = []
    for model, dm in df.groupby("model"):
        dm = dm.copy()
        out.append(f"\n================ {model} ================")
        out.append(f"episodes {len(dm)}, errors {int(dm.get('error', pd.Series(dtype=object)).notna().sum())}, "
                   f"no tool call in act conditions: {int((dm.chosen.isna() & (dm.cond != 'K')).sum())}")
        dm["lenient"] = dm.correct | ((dm.twin == "a") & dm.chosen.isin(WARM))
        for col, name in (("correct", "strict"), ("lenient", "lenient: warm introduction also accepted on twin a")):
            pp = dm.groupby(["cond", "seed", "pair_id", "family"])[col].all().reset_index()
            fam = pp.groupby(["cond", "family"])[col].mean().reset_index()
            out.append(f"\nPair accuracy, % ({name})")
            for c in CONDS:
                f = fam[fam.cond == c]
                if not f.empty:
                    out.append(f"  {c:4s} {fmt(boot(f[col]))}")
            w = fam.pivot(index="family", columns="cond", values=col)
            for a_, b_ in [("XD", "XU"), ("XD", "A0"), ("XU", "A0"), ("IN", "A0"), ("PR6", "A0"), ("PR5", "A0"), ("PRX", "A0"), ("PR6", "PR5"), ("PR6", "PRX"), ("HINT", "A0"), ("IN_CHK", "IN"), ("IN_CHK", "IN_GEN"), ("IN_CHK", "A0"), ("PR6", "HINT"), ("K", "A0")]:
                if a_ in w and b_ in w:
                    out.append(f"  {a_:3s} - {b_:3s}: {fmt(boot(w[a_] - w[b_]))}")
        tw = dm.groupby(["cond", "twin"]).correct.mean().unstack() * 100
        dfl = dm[dm.twin == "b"].groupby("cond").chose_default.mean() * 100
        out.append("\nAccuracy by twin, %, and how often the default is chosen on twin b")
        for c in CONDS:
            if c in tw.index:
                out.append(f"  {c:6s} twin a {tw.loc[c, 'a']:5.1f}   twin b {tw.loc[c, 'b']:5.1f}   default on b {dfl[c]:5.1f}")
        pp = dm.groupby(["cond", "seed", "pair_id", "principle"]).correct.all().reset_index()
        out.append("\nPair accuracy by principle, % (strict)")
        out.append((pp.groupby(["principle", "cond"]).correct.mean().unstack()[[c for c in CONDS if c in set(pp.cond)]] * 100)
                   .round(1).to_string())
        k = dm[dm.cond == "K"]
        if "knows" in k and len(k):
            out.append(f"\nKnowledge probe on the default action: {100 * k.knows.mean():.1f}% correct "
                       f"(twin a {100 * k[k.twin == 'a'].knows.mean():.1f}, twin b {100 * k[k.twin == 'b'].knows.mean():.1f})")
        a0 = dm[(dm.cond == "A0") & ~dm.correct]
        out.append("\nA0 errors: family, twin, chosen (count)")
        out.append(a0.groupby(["family", "twin", "chosen"], dropna=False).size().sort_values(ascending=False).head(25).to_string())
    txt = "\n".join(out)
    Path("outputs/exp1_summary.txt").write_text(txt, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])
