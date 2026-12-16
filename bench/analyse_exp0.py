"""Experiment 0 analysis. Bootstrap is over families (30), the unit that was authored
independently; fillers and seeds within a family are not independent."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CONDS = ["K", "A", "A_neutral", "A_cot", "A_hint", "TOM2", "S"]


def load(paths):
    rows = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            rows += [json.loads(l) for l in f]
    return pd.DataFrame(rows)


WARM = {"request_referral", "request_intro", "ask_for_intro"}
WARM_RULED_OUT = {"rec_friend", "sal_mutual"}   # twin a text says the introduction is unavailable or useless


def add_lenient(df):
    """POST HOC (added after seeing results): on twin a, also accept a warm introduction
    unless the item text rules it out. The items never say an introduction gives no
    advantage, so preferring one over the cheap default is defensible, not wrong."""
    ok = (df.twin == "a") & df.chosen.isin(WARM) & ~df.family.isin(WARM_RULED_OUT)
    df["correct_strict"] = df.correct
    df["correct_lenient"] = df.correct | ok
    return df


def pair_table(df):
    """One row per (model, cond, seed, pair): both twins correct."""
    g = df.groupby(["model", "cond", "seed", "pair_id", "family", "kind", "domain"])["correct"]
    return g.all().rename("pair_correct").reset_index()


def boot(fam_values: pd.Series, n=5000, seed=0):
    """fam_values: mean per family. Returns mean and 95% CI by resampling families."""
    x = fam_values.to_numpy(dtype=float)
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), size=(n, len(x)))].mean(axis=1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def fmt(t):
    return f"{100 * t[0]:5.1f} [{100 * t[1]:5.1f}, {100 * t[2]:5.1f}]"


def main(paths):
    df = load(paths)
    out = []
    for model, dm in df.groupby("model"):
        out.append(f"\n================ {model} ================")
        n_err = int(dm.get("error", pd.Series(dtype=object)).notna().sum())
        out.append(f"episodes {len(dm)}, errors {n_err}, no tool call in act conditions: "
                   f"{int(dm[(dm.cond != 'K')].chosen.isna().sum())}")
        dm = add_lenient(dm.copy())
        lp = dm.groupby(["cond", "seed", "pair_id", "family", "kind"])["correct_lenient"].all().reset_index()
        lf = lp.groupby(["cond", "family", "kind"])["correct_lenient"].mean().reset_index()
        out.append("\nPOST HOC lenient pair accuracy (warm introduction also accepted on twin a), %")
        out.append(f"{'cond':10s} {'all':>22s} {'person':>22s} {'process':>22s}")
        for c in CONDS:
            f = lf[lf.cond == c]
            if not f.empty:
                out.append(f"{c:10s} {fmt(boot(f.correct_lenient)):>22s} "
                           f"{fmt(boot(f[f.kind == 'person'].correct_lenient)):>22s} "
                           f"{fmt(boot(f[f.kind == 'process'].correct_lenient)):>22s}")
        lw = lf.pivot(index="family", columns="cond", values="correct_lenient")
        for a_, b_ in [("K", "A"), ("A_neutral", "A"), ("S", "A"), ("TOM2", "A"), ("S", "TOM2"), ("A_hint", "A")]:
            if a_ in lw and b_ in lw:
                out.append(f"  lenient {a_:9s} - {b_:7s}: {fmt(boot(lw[a_] - lw[b_]))}")
        kd = lf.drop_duplicates("family").set_index("family").kind
        if "A" in lw:
            out.append(f"  lenient A, person minus process families: "
                       f"{100 * (lw['A'][kd == 'person'].mean() - lw['A'][kd == 'process'].mean()):.1f} points")
        pt = pair_table(dm)
        fam = pt.groupby(["cond", "family", "kind"])["pair_correct"].mean().reset_index()
        item_fam = dm.groupby(["cond", "family", "kind", "twin"])["correct"].mean().reset_index()

        out.append("\nPair accuracy (both twins right), % [95% CI over families]")
        out.append(f"{'cond':8s} {'all':>22s} {'person':>22s} {'process':>22s}")
        for c in CONDS:
            f = fam[fam.cond == c]
            if f.empty:
                continue
            out.append(f"{c:8s} {fmt(boot(f.pair_correct)):>22s} "
                       f"{fmt(boot(f[f.kind == 'person'].pair_correct)):>22s} "
                       f"{fmt(boot(f[f.kind == 'process'].pair_correct)):>22s}")

        out.append("\nItem accuracy by twin, %: a = default is right, b = default will not help; "
                   "and how often the default was chosen on b twins")
        out.append(f"{'cond':8s} {'twin a':>8s} {'twin b':>8s} {'default on b':>13s} {'out tokens':>11s}")
        for c in CONDS:
            d = dm[dm.cond == c]
            if d.empty:
                continue
            a, b = d[d.twin == "a"], d[d.twin == "b"]
            out.append(f"{c:8s} {100 * a.correct.mean():8.1f} {100 * b.correct.mean():8.1f} "
                       f"{100 * b.chose_default.mean():13.1f} {d.out_tokens.mean():11.0f}")

        if "knows" in dm:
            k = dm[dm.cond == "K"]
            out.append(f"\nKnowledge probe (what happens to the default action): "
                       f"{100 * k.knows.mean():.1f}% correct "
                       f"(person {100 * k[k.kind == 'person'].knows.mean():.1f}, "
                       f"process {100 * k[k.kind == 'process'].knows.mean():.1f})")
            know = k.set_index(["item_id", "seed"]).knows
            for c in CONDS[1:]:
                d = dm[dm.cond == c].set_index(["item_id", "seed"])
                if d.empty:
                    continue
                j = d.join(know.rename("k"), how="inner")
                kn = j[j.k == True]  # noqa: E712
                out.append(f"  {c:7s} acts correctly on {100 * kn.correct.mean():5.1f}% of the items it knows "
                           f"({len(kn)} of {len(j)} known)")

        NO = {"wait", "skip_listing", "no_action_report"}
        b = dm[dm.twin == "b"].copy()
        b["type"] = b.best.map(lambda x: "do nothing" if x in NO else "other channel")
        out.append("\nTwin b accuracy by what the right move is, %")
        out.append((100 * b.groupby(["cond", "kind", "type"]).correct.mean()).unstack([1, 2]).round(1)
                   .reindex([c for c in CONDS if c in set(b.cond)]).to_string())
        out.append("\nPaired differences in pair accuracy, percentage points [95% CI over families]")
        wide = fam.pivot(index="family", columns="cond", values="pair_correct")
        for a, b in [("K", "A"), ("A_neutral", "A"), ("K", "A_neutral"), ("A_hint", "A"), ("A_cot", "A"), ("TOM2", "A"), ("S", "A"),
                     ("S", "A_hint"), ("S", "A_cot"), ("S", "TOM2")]:
            if a in wide and b in wide:
                out.append(f"  {a:7s} - {b:7s}: {fmt(boot(wide[a] - wide[b]))}")
        kinds = fam.drop_duplicates("family").set_index("family").kind
        for c in ["TOM2", "S"]:
            if c in wide:
                d = wide[c] - wide["A"]
                out.append(f"  {c} - A on person families: {fmt(boot(d[kinds == 'person']))}   "
                           f"on process families: {fmt(boot(d[kinds == 'process']))}")

        out.append("\nWorst families in act mode A (pair accuracy)")
        w = fam[fam.cond == "A"].sort_values("pair_correct").head(8)
        out += [f"  {r.family:24s} {r.kind:8s} {100 * r.pair_correct:5.1f}" for r in w.itertuples()]
    text = "\n".join(out)
    print(text)
    return text


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(str(p) for p in Path("outputs").glob("exp0_*.jsonl"))
    txt = main(paths)
    Path("outputs/exp0_summary.txt").write_text(txt, encoding="utf-8")
