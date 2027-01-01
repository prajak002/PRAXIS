"""Experiment 6a: memory-management policies replayed on logged episodes (no new model calls).

A stream is one pair at one seed, met in an order: first one twin, later the other. One stored
episode is in memory at the start. Twin a is a situation the episode does not apply to; twin b
is one it does apply to. A stream scores when both steps are right.

Policies, each built only from logged episodes of the same model, item and seed:
  NO_MEMORY   the episode was never stored, or was unlearned in advance      -> A0, A0
  KEEP        the episode is always shown                                    -> IN, IN
  DISTIL      the episode is replaced by a one-sentence lesson               -> IN_RULE, IN_RULE
  GATE        a judge decides at every use; the episode is hidden when judged
              invalid and stays in the store                                 -> IN_JUDGE, IN_JUDGE
  UNLEARN     the same judge at step 1; if it says invalid the episode is
              deleted for good, so step 2 runs without it                    -> IN_JUDGE, then A0 if
                                                                                deleted else IN_JUDGE
  CHECK       the episode is kept and tested against the evidence at each use -> IN_CHK, IN_CHK
  CHECK2      the same with the explicit unknown branch                      -> IN_CHK2, IN_CHK2

Only UNLEARN depends on the order. The replay assumes the step-2 episode does not depend on
what the agent did at step 1 other than through the store; it is a composition of logged
single-step episodes, not a run of a two-step agent.

usage: python bench/analyse_unlearn.py outputs/exp2_M.jsonl outputs/exp3_M.jsonl outputs/exp3c_M.jsonl [...] [--out FILE]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

POLICIES = ["NO_MEMORY", "KEEP", "DISTIL", "GATE", "UNLEARN", "CHECK", "CHECK2"]
SINGLE = {"NO_MEMORY": "A0", "KEEP": "IN", "DISTIL": "IN_RULE", "GATE": "IN_JUDGE", "CHECK": "IN_CHK", "CHECK2": "IN_CHK2"}


def as_bool(s):
    return s.map(lambda v: v is True or str(v) == "True")


def streams(dm):
    """One row per (pair, seed, order) with a 0/1 column per policy, plus deletion flags."""
    dm = dm.copy()
    dm["correct"] = as_bool(dm.correct)
    ok = dm.pivot_table(index=["family", "pair_id", "seed", "twin"], columns="cond", values="correct", aggfunc="first")
    jv = as_bool(dm[dm.cond == "IN_JUDGE"].set_index(["family", "pair_id", "seed", "twin"]).judge_valid)
    rows = []
    for (fam, pair, seed), g in ok.groupby(level=[0, 1, 2]):
        g = g.droplevel([0, 1, 2])
        if set(g.index) != {"a", "b"}:
            continue
        for first, second in (("a", "b"), ("b", "a")):
            r = {"family": fam, "pair_id": pair, "seed": seed, "order": first + ">" + second}
            for pol, cond in SINGLE.items():
                if cond in g.columns:
                    r[pol] = float(bool(g.loc[first, cond]) and bool(g.loc[second, cond]))
            if "IN_JUDGE" in g.columns:
                deleted = not bool(jv.loc[(fam, pair, seed, first)])
                step2 = g.loc[second, "A0"] if deleted else g.loc[second, "IN_JUDGE"]
                r["UNLEARN"] = float(bool(g.loc[first, "IN_JUDGE"]) and bool(step2))
                r["deleted_at_step1"] = float(deleted)
                r["step2_UNLEARN"] = float(bool(step2))
                r["step2_CHECK"] = float(bool(g.loc[second, "IN_CHK"]))
            rows.append(r)
    return pd.DataFrame(rows)


def boot(fam_means, n=10000, seed=0):
    """Mean and 95% interval, resampling families (items inside a family share wording)."""
    rng = np.random.default_rng(seed)
    x = np.asarray(fam_means, dtype=float)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    m = x[idx].mean(axis=1)
    return 100 * x.mean(), 100 * np.percentile(m, 2.5), 100 * np.percentile(m, 97.5)


def main(paths, out=None):
    df = pd.concat([pd.read_json(p, lines=True, dtype=False) for p in paths])
    res, lines = {}, []
    for model, dm in df.groupby("model"):
        st = streams(dm)
        pols = [p for p in POLICIES if p in st.columns]
        res[model] = {}
        lines.append(f"\n================ {model} ================")
        for order in ("a>b", "b>a", "both"):
            so = st if order == "both" else st[st.order == order]
            fam = so.groupby("family")[pols].mean()
            lines.append(f"\nStream accuracy, % (both steps right), order {order}, bootstrap over {len(fam)} families")
            res[model][order] = {}
            for p in pols:
                m, lo, hi = boot(fam[p].values)
                res[model][order][p] = {"mean": round(m, 1), "lo": round(lo, 1), "hi": round(hi, 1)}
                lines.append(f"  {p:10s} {m:5.1f} [{lo:5.1f}, {hi:5.1f}]")
            if "UNLEARN" in pols:
                for a, b in (("CHECK", "UNLEARN"), ("CHECK", "GATE"), ("CHECK", "NO_MEMORY"), ("GATE", "UNLEARN"), ("CHECK2", "UNLEARN")):
                    if a in pols and b in pols:
                        m, lo, hi = boot((fam[a] - fam[b]).values)
                        res[model][order][f"{a}-{b}"] = {"mean": round(m, 1), "lo": round(lo, 1), "hi": round(hi, 1)}
                        lines.append(f"  {a} - {b}: {m:+5.1f} [{lo:5.1f}, {hi:5.1f}]")
        if "UNLEARN" in pols:
            for order, label in (("a>b", "episode does not apply first, applies later"), ("b>a", "episode applies first, not later")):
                so = st[st.order == order]
                d = so[so.deleted_at_step1 == 1]
                res[model][order]["deleted_at_step1"] = round(100 * so.deleted_at_step1.mean(), 1)
                line = f"\nOrder {order} ({label}): episode deleted at step 1 in {100 * so.deleted_at_step1.mean():.1f}% of streams"
                if len(d):
                    res[model][order]["step2_after_deletion"] = {"UNLEARN": round(100 * d.step2_UNLEARN.mean(), 1), "CHECK": round(100 * d.step2_CHECK.mean(), 1), "n": int(len(d))}
                    line += f"; step-2 accuracy on those {len(d)} streams: without the episode {100 * d.step2_UNLEARN.mean():.1f}, kept and checked {100 * d.step2_CHECK.mean():.1f}"
                lines.append(line)
    txt = "\n".join(lines)
    print(txt)
    if out:
        Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
        Path(out).with_suffix(".txt").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        args = args[:i] + args[i + 2:]
    main(args, out)
