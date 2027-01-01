"""Does the no-memory false-alarm rate predict what the applicability check is worth?

Exploratory: this analysis was designed on 1 January 2027 after all the runs it uses were seen.
It is not one of the pre-set rules and is reported as exploratory.

For every model with A0, IN and IN_CHK on the crypto benchmark (72 items, 18 families, 5 seeds):
  false alarm   share of twin-a items (episode does not apply, default is right) where the agent
                with no memory (A0) leaves the default
  missed break  share of twin-b items where the A0 agent keeps the default
  gain          strict pair accuracy of IN_CHK minus A0 (and minus IN)
Two levels: across models (n = number of models) and across model x family cells, with a
bootstrap over the 18 families for the within-model slope.

usage: python bench/analyse_falsealarm.py outputs/exp2_*.jsonl outputs/exp6_[gu]*.jsonl [--out FILE]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analyse_unlearn import as_bool  # noqa: E402

NEED = ["A0", "IN", "IN_CHK"]


def load(paths):
    df = pd.concat([pd.read_json(p, lines=True, dtype=False) for p in paths])
    df = df[df.cond.isin(NEED + ["IN_CHK2"])].copy()
    df["correct"] = as_bool(df.correct)
    df["chose_default"] = as_bool(df.chose_default)
    df["acted"] = df.chosen.notna()
    return df


def cells(df):
    """One row per model x family: A0 false alarm, A0 missed break, pair accuracy per condition."""
    rows = []
    for (model, fam), g in df.groupby(["model", "family"]):
        a0 = g[g.cond == "A0"]
        r = {"model": model, "family": fam, "principle": g.principle.iloc[0],
             "false_alarm": float((~a0[a0.twin == "a"].chose_default & a0[a0.twin == "a"].acted).mean()),
             "missed_break": float(a0[a0.twin == "b"].chose_default.mean())}
        for c in NEED + ["IN_CHK2"]:
            gc = g[g.cond == c]
            if len(gc):
                r[c] = float(gc.groupby(["seed", "pair_id"]).correct.all().mean())
                r[c + "_fa"] = float((~gc[gc.twin == "a"].chose_default & gc[gc.twin == "a"].acted).mean())
        rows.append(r)
    return pd.DataFrame(rows)


def corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.std() == 0 or y.std() == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def spearman(x, y):
    return corr(pd.Series(x).rank(), pd.Series(y).rank())


def perm_p(x, y, n=100000, seed=0):
    """Two-sided exact-style permutation p for Pearson r (small n)."""
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x, float), np.asarray(y, float)
    obs = abs(corr(x, y))
    hits = sum(abs(corr(x, rng.permutation(y))) >= obs - 1e-12 for _ in range(n))
    return (hits + 1) / (n + 1)


def main(paths, out="outputs/falsealarm_summary.txt", sound=False):
    df = load(paths)
    if sound:
        # robustness: only the items the audit in bench/analyse_items.py finds no flaw in
        from analyse_items import contradictions
        bad = {k.rsplit(".", 1)[0] for k in contradictions()}
        df = df[~df.pair_id.isin(bad) & ~df.principle.isin(["lifetime", "trust"])]
    keep = [m for m, g in df.groupby("model") if set(NEED) <= set(g.cond)]
    c = cells(df[df.model.isin(keep)])
    m = c.groupby("model")[["false_alarm", "missed_break"] + NEED + ["IN_CHK_fa"]].mean()
    m["gain_vs_A0"] = m.IN_CHK - m.A0
    m["gain_vs_IN"] = m.IN_CHK - m.IN
    m["fa_removed"] = m.false_alarm - m.IN_CHK_fa
    m = m.sort_values("false_alarm")
    L = ["Exploratory (designed after the runs were seen): false-alarm rate without memory against the gain from the check",
         f"items: {'sound subset only (no lifetime, no trust, no self-contradicting pair)' if sound else 'all 72'}; pairs {df.pair_id.nunique()}, families {df.family.nunique()}", "",
         "Per model, % (mean over families)",
         f"{'model':40s} {'A0 false alarm':>14s} {'A0 missed':>10s} {'A0':>6s} {'IN':>6s} {'IN_CHK':>7s} {'CHK-A0':>7s} {'CHK-IN':>7s} {'CHK false alarm':>16s}"]
    for name, r in m.iterrows():
        L.append(f"{name:40s} {100*r.false_alarm:14.1f} {100*r.missed_break:10.1f} {100*r.A0:6.1f} {100*r.IN:6.1f} {100*r.IN_CHK:7.1f} "
                 f"{100*r.gain_vs_A0:7.1f} {100*r.gain_vs_IN:7.1f} {100*r.IN_CHK_fa:16.1f}")
    res = {"models": json.loads(m.to_json(orient="index")), "across_models": {}, "cells": {}}
    L += ["", f"Across models (n = {len(m)})"]
    for y in ["gain_vs_A0", "gain_vs_IN"]:
        for x in ["false_alarm", "missed_break"]:
            r, rho, p = corr(m[x], m[y]), spearman(m[x], m[y]), perm_p(m[x], m[y])
            slope = float(np.polyfit(m[x], m[y], 1)[0])
            res["across_models"][f"{y}~{x}"] = {"pearson": r, "spearman": rho, "perm_p": p, "slope": slope}
            L.append(f"  {y} on A0 {x:12s}: Pearson r = {r:+.2f}, Spearman = {rho:+.2f}, permutation p = {p:.3f}, "
                     f"slope = {slope:+.2f} points of gain per point")
    # model x family cells: pooled, and within model (model means removed), bootstrap over families
    c["gain"] = c.IN_CHK - c.A0
    cw = c.copy()
    for col in ["gain", "false_alarm"]:
        cw[col] = cw[col] - cw.groupby("model")[col].transform("mean")
    fams = sorted(c.family.unique())
    rng = np.random.default_rng(0)

    def slope_of(d):
        return float(np.polyfit(d.false_alarm, d.gain, 1)[0]) if d.false_alarm.std() > 0 else float("nan")

    def bootci(d):
        by = {f: d[d.family == f] for f in fams}
        s = [slope_of(pd.concat([by[f] for f in rng.choice(fams, len(fams))])) for _ in range(5000)]
        return float(np.nanpercentile(s, 2.5)), float(np.nanpercentile(s, 97.5))

    L += ["", f"Model x family cells (n = {len(c)}); interval from 5,000 bootstrap resamples of families"]
    for label, d in [("pooled", c), ("within model (model means removed)", cw)]:
        s, (lo, hi), r = slope_of(d), bootci(d), corr(d.false_alarm, d.gain)
        res["cells"][label] = {"slope": s, "lo": lo, "hi": hi, "pearson": r}
        L.append(f"  {label:36s}: slope = {s:+.2f} [{lo:+.2f}, {hi:+.2f}], Pearson r = {r:+.2f}")
    L += ["", "Within each model, across its families: Pearson r of gain with A0 false alarm"]
    for name in m.index:
        d = c[c.model == name]
        L.append(f"  {name:40s} r = {corr(d.false_alarm, d.gain):+.2f}")
    L += ["", "Where the gain comes from: false alarms removed by the check (A0 false alarm minus IN_CHK false alarm), points",
          *[f"  {name:40s} {100*r.fa_removed:+6.1f}   of a gain of {100*r.gain_vs_A0:+6.1f}" for name, r in m.iterrows()]]
    txt = "\n".join(L)
    Path(out).write_text(txt, encoding="utf-8")
    Path(out).with_suffix(".json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    c.to_csv(Path(out).with_name(Path(out).stem + "_cells.csv"), index=False)
    print(txt)


if __name__ == "__main__":
    a = sys.argv[1:]
    o = "outputs/falsealarm_summary.txt"
    if "--out" in a:
        i = a.index("--out"); o = a[i + 1]; a = a[:i] + a[i + 2:]
    sound = "--sound" in a
    main([x for x in a if x != "--sound"], o, sound)
