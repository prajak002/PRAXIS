"""Experiment 8 analysis (research/exp8_design.md): the check on the repaired crypto items (8c),
on the institutional items (8d), and on both together (36 families).

Families of the two settings never share an id, so rows are pooled by family and the bootstrap
resamples families. The prediction rule uses the line fitted in 8a on the sound v1 items:
    gain over no memory (points) = -8.6 + 0.76 * (no-memory false-alarm rate, %)

usage: python bench/analyse_exp8.py FILE [FILE ...] [--out outputs/exp8_summary.txt]
       (any mix of crypto and institutional episode files; rows are grouped by the model field)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analyse_unlearn import as_bool, boot  # noqa: E402

A, B = -8.6, 0.76
CONTRASTS = [("IN_CHK", "IN"), ("IN_CHK", "A0"), ("IN_CHK", "IN_GEN"), ("IN_CHK2", "IN_CHK"), ("IN", "A0")]


def fmt(t):
    return f"{t[0]:+6.1f} [{t[1]:+6.1f}, {t[2]:+6.1f}]"


def main(paths, out="outputs/exp8_summary.txt"):
    df = pd.concat([pd.read_json(p, lines=True, dtype=False) for p in paths])
    df = df[df.cond.isin(["A0", "IN", "IN_GEN", "IN_CHK", "IN_CHK2"])].copy()
    df["correct"], df["chose_default"] = as_bool(df.correct), as_bool(df.chose_default)
    df["setting"] = df.domain.map(lambda d: "crypto" if d in ("tls_service", "vpn_gateway", "signed_updates") else "institutional")
    L, res = [], {}
    for model, dm in df.groupby("model"):
        L.append(f"\n================ {model} ================")
        L.append(f"episodes {len(dm)}, errors {int(dm.get('error', pd.Series(dtype=object)).notna().sum())}, no tool call {int(dm.chosen.isna().sum())}")
        res[model] = {}
        for label, d in [("crypto", dm[dm.setting == "crypto"]), ("institutional", dm[dm.setting == "institutional"]), ("both", dm)]:
            if d.empty or (label == "both" and dm.setting.nunique() < 2):
                continue
            fam = (d.groupby(["cond", "seed", "pair_id", "family"]).correct.all().reset_index()
                   .groupby(["cond", "family"]).correct.mean().unstack(0))
            a0 = d[(d.cond == "A0") & (d.twin == "a")]
            fa = 100 * float((~a0.chose_default & a0.chosen.notna()).mean()) if len(a0) else float("nan")
            L.append(f"\n{label}: {len(fam)} families; no-memory false alarm {fa:.1f}%")
            L.append("  pair accuracy, %: " + "  ".join(f"{c} {100 * fam[c].mean():.1f}" for c in fam.columns))
            r = {"families": int(len(fam)), "false_alarm": fa, "acc": {c: 100 * float(fam[c].mean()) for c in fam.columns}}
            for x, y in CONTRASTS:
                if x in fam and y in fam:
                    t = boot((fam[x] - fam[y]).dropna())
                    r[f"{x}-{y}"] = t
                    L.append(f"  {x:7s} - {y:6s}: {fmt(t)}")
            if "A0" in fam and "IN_CHK" in fam:
                gain, pred = r["IN_CHK-A0"][0], A + B * fa
                r["predicted_gain"] = pred
                room = 100 * float(fam.A0.mean()) < 90
                L.append(f"  rule 3 (prediction): predicted gain {pred:+.1f}, observed {gain:+.1f}, error {gain - pred:+.1f} "
                         f"-> {'within 15' if abs(gain - pred) <= 15 else 'outside 15'}")
                if not room:
                    L.append("  no-memory pair accuracy is 90 or above: rules 1 and 2 not testable here (no room)")
                else:
                    for x, y in (("IN_CHK", "IN"), ("IN_CHK", "A0")):
                        t = r[f"{x}-{y}"]
                        L.append(f"  rule {'1' if y == 'IN' else '2'}: {x} - {y} >= 8 with interval excluding zero: "
                                 f"{'PASS' if t[0] >= 8 and t[1] > 0 else 'FAIL'}")
            res[model][label] = r
    txt = "\n".join(L)
    Path(out).write_text(txt, encoding="utf-8")
    Path(out).with_suffix(".json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    a = sys.argv[1:]
    o = "outputs/exp8_summary.txt"
    if "--out" in a:
        i = a.index("--out"); o = a[i + 1]; a = a[:i] + a[i + 2:]
    main(a, o)
