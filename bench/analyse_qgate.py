"""Experiment 7 analysis: the quantile gate, scored by the rules in research/exp7_design.md.

Inputs: one QSCORE file from bench/run_qgate.py and the logged episode files of the same model
(conditions A0, IN and, where present, IN_CHK, IN_CHK2, IN_JUDGE).

A gate outcome is turned into an action by composition: release -> the logged IN episode of the
same item and seed, suppress or unknown -> the logged A0 episode. Thresholds are set
leave-one-family-out from the scores of the other families.

usage: python bench/analyse_qgate.py outputs/exp7_qscore_M.jsonl [outputs/exp7_qact_M.jsonl] outputs/exp6_M.jsonl [...] [--out FILE] [--alpha 0.10]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analyse_unlearn import as_bool, boot, streams  # noqa: E402

VALUE = {"holds": 1.0, "unknown": 0.5, "does_not_hold": 0.0}
IDX = ["family", "pair_id", "seed", "twin"]


def conformal(cal_a, cal_b, alpha):
    """Class-conditional split-conformal thresholds. Release if s > t_hi, suppress if s < t_lo."""
    a, b = np.sort(cal_a), np.sort(cal_b)
    k = math.ceil((len(a) + 1) * (1 - alpha))
    t_hi = a[k - 1] if k <= len(a) else math.inf
    k = math.floor((len(b) + 1) * alpha)
    t_lo = b[k - 1] if k >= 1 else -math.inf
    return t_lo, t_hi


def decide(s, t_lo, t_hi):
    rel, sup = s > t_hi, s < t_lo
    if rel and sup:
        return "release" if s >= 0.5 else "suppress"
    return "release" if rel else ("suppress" if sup else "unknown")


def gate(tab, col, alpha, kind):
    """Decision per row of tab, thresholds from the other families."""
    out = pd.Series(index=tab.index, dtype=object)
    fam = tab.index.get_level_values("family")
    twin = tab.index.get_level_values("twin")
    for f in sorted(set(fam)):
        cal, test = tab[fam != f], tab[fam == f]
        ctw = twin[fam != f]
        if kind == "conformal":
            t_lo, t_hi = conformal(cal.loc[ctw == "a", col].values, cal.loc[ctw == "b", col].values, alpha)
        elif kind == "band":
            t_lo, t_hi = np.quantile(cal[col].values, alpha), np.quantile(cal[col].values, 1 - alpha)
        else:  # vote
            t_lo, t_hi = 0.5, 0.5
        out[test.index] = [decide(s, t_lo, t_hi) for s in test[col].values]
    return out


def acted(tab, dec):
    return np.where(dec == "release", tab["IN"], tab["A0"]).astype(float)


def pair_fam(tab, col):
    """Strict pair accuracy per family: both twins right at the same seed."""
    p = tab[col].unstack("twin")
    return (p["a"] * p["b"]).groupby(level="family").mean()


def main(paths, out=None, alpha=0.10):
    df = pd.concat([pd.read_json(p, lines=True, dtype=False) for p in paths])
    res, lines = {}, []
    for model, dm in df.groupby("model"):
        q = dm[(dm.cond == "QSCORE") & dm.verdicts.notna()] if "verdicts" in dm else dm.iloc[:0]
        if not len(q):
            continue
        ep = dm[dm.cond != "QSCORE"].copy()
        ep["correct"] = as_bool(ep.correct).astype(float)
        tab = ep.pivot_table(index=IDX, columns="cond", values="correct", aggfunc="first")
        qs = q.set_index(IDX)
        tab["s"] = qs.verdicts.map(lambda v: float(np.mean([VALUE.get(x, 0.5) for x in v])))
        tab["s1"] = qs.verdicts.map(lambda v: VALUE.get(v[0], 0.5))
        n_all = len(tab)
        tab = tab.dropna(subset=["s", "A0", "IN"])
        for o in ("release", "suppress", "unknown"):  # a missing action call counts as wrong
            if "QACT_" + o in tab:
                tab["QACT_" + o] = tab["QACT_" + o].fillna(0.0)
        twin = tab.index.get_level_values("twin")
        applies = twin == "b"
        R = res[model] = {"alpha": alpha, "rows": int(len(tab)), "rows_missing_score": int(n_all - len(tab))}
        lines.append(f"\n================ {model} ================")
        lines.append(f"{len(tab)} scored situations ({n_all - len(tab)} without a score), alpha = {alpha}")
        s = tab["s"]
        lines.append("score distribution (share of situations at each value):")
        for lab, m in (("episode does not apply", ~applies), ("episode applies", applies)):
            vc = s[m].round(1).value_counts(normalize=True).sort_index()
            lines.append(f"  {lab:24s} " + "  ".join(f"{k:.1f}:{100 * v:.0f}%" for k, v in vc.items()))
        unparsed = q.verdicts.map(lambda v: sum(x is None for x in v)).sum()
        lines.append(f"unparsed verdicts: {unparsed} of {int(q.verdicts.map(len).sum())}")

        dec = {"QGATE": gate(tab, "s", alpha, "conformal"), "QGATE-K1": gate(tab, "s1", alpha, "conformal"),
               "BAND": gate(tab, "s", alpha, "band"), "VOTE": gate(tab, "s", alpha, "vote"),
               "ORACLE": pd.Series(np.where(applies, "release", "suppress"), index=tab.index)}
        for name, d in dec.items():
            tab[name] = acted(tab, d)
        pols = ["A0", "IN"] + [c for c in ("IN_CHK", "IN_CHK2", "IN_JUDGE") if c in tab] + list(dec)
        # 7b: the outcome is passed to the agent as a sentence; the action is the call made under that sentence
        has_v = all("QACT_" + o in tab for o in ("release", "suppress", "unknown"))
        if has_v:
            for name, d in dec.items():
                tab[name + "-V"] = np.select([d == "release", d == "suppress"], [tab["QACT_release"], tab["QACT_suppress"]],
                                             tab["QACT_unknown"]).astype(float)
                pols.append(name + "-V")
            tab["ALL-UNKNOWN-V"] = tab["QACT_unknown"]
            pols.append("ALL-UNKNOWN-V")
        fam = pd.DataFrame({p: pair_fam(tab, p) for p in pols})
        try:
            st = streams(dm[dm.cond != "QSCORE"])
            if "UNLEARN" in st:
                fam["UNLEARN"] = st.groupby("family")["UNLEARN"].mean()
                pols.append("UNLEARN")
        except Exception as e:  # the replay needs IN_JUDGE; absent on some models
            lines.append(f"(no UNLEARN stream policy: {e!r})")

        lines.append(f"\nStrict pair accuracy, %, bootstrap over {len(fam)} families (UNLEARN: two-step streams)")
        R["accuracy"] = {}
        for p in pols:
            m, lo, hi = boot(fam[p].values)
            R["accuracy"][p] = {"mean": round(m, 1), "lo": round(lo, 1), "hi": round(hi, 1)}
            lines.append(f"  {p:9s} {m:5.1f} [{lo:5.1f}, {hi:5.1f}]")

        lines.append("\nGate outcomes, % of situations")
        R["rates"] = {}
        for name in ("QGATE", "QGATE-K1", "BAND", "VOTE"):
            d = dec[name]
            r = {"release_when_not_applies": 100 * (d[~applies] == "release").mean(),
                 "suppress_when_applies": 100 * (d[applies] == "suppress").mean(),
                 "release_when_applies": 100 * (d[applies] == "release").mean(),
                 "unknown": 100 * (d == "unknown").mean()}
            R["rates"][name] = {k: round(v, 1) for k, v in r.items()}
            lines.append(f"  {name:9s} released though it does not apply {r['release_when_not_applies']:5.1f}   "
                         f"suppressed though it applies {r['suppress_when_applies']:5.1f}   "
                         f"released when it applies {r['release_when_applies']:5.1f}   unknown {r['unknown']:5.1f}")
        d = dec["QGATE"].unstack("twin")
        hidden = d[d["a"] != "release"]
        R["reactivation"] = {"n": int(len(hidden)), "rate": round(100 * (hidden["b"] == "release").mean(), 1) if len(hidden) else None}
        lines.append(f"Reactivation: episode hidden at step 1 (twin a) in {len(hidden)} streams, released at step 2 (twin b) in "
                     f"{R['reactivation']['rate']}% of them")

        def diff(a, b):
            m, lo, hi = boot((fam[a] - fam[b]).values)
            R.setdefault("diffs", {})[f"{a}-{b}"] = {"mean": round(m, 1), "lo": round(lo, 1), "hi": round(hi, 1)}
            return m, lo, hi

        def at_least(a, b, t):
            if b not in fam:
                return f"{a} - {b}: not available"
            m, lo, hi = diff(a, b)
            return f"{a} - {b} = {m:+.1f} [{lo:.1f}, {hi:.1f}]  need >= {t}, interval excluding 0: {'PASS' if m >= t and lo > 0 else 'FAIL'}"

        def versus(a, b):
            if b not in fam:
                return f"{a} - {b}: not available"
            m, lo, hi = diff(a, b)
            v = "better" if (m >= 5 and lo > 0) else ("worse" if hi < 0 else "no different")
            return f"{a} - {b} = {m:+.1f} [{lo:.1f}, {hi:.1f}]: {v}"

        room, lo_r, hi_r = diff("ORACLE", "A0")
        lines.append(f"\nRules (research/exp7_design.md). Room for any gate: ORACLE - A0 = {room:+.1f} [{lo_r:.1f}, {hi_r:.1f}]"
                     + ("" if room >= 8 else "  -> below 8: rules not testable on this model"))
        rq = R["rates"]["QGATE"]
        ok4 = rq["release_when_not_applies"] <= 100 * alpha + 5 and rq["suppress_when_applies"] <= 100 * alpha + 5
        rules = ["1. " + at_least("QGATE", "A0", 8), "   " + at_least("QGATE", "IN", 8),
                 "2. " + versus("QGATE", "IN_CHK"), "   " + versus("QGATE", "IN_CHK2"),
                 "3. " + at_least("QGATE", "QGATE-K1", 5),
                 f"4. release when not applies {rq['release_when_not_applies']:.1f}%, suppress when applies "
                 f"{rq['suppress_when_applies']:.1f}%; each must be <= {100 * alpha + 5:.0f}%: {'PASS' if ok4 else 'FAIL'}",
                 "5. " + at_least("QGATE", "BAND", 5), "6. " + at_least("QGATE", "UNLEARN", 8),
                 "7. " + at_least("QGATE", "IN_JUDGE", 8)]
        R["rules"] = rules
        lines += rules
        if has_v:
            tw = tab.groupby(level="twin")[[c for c in pols if c in tab]].mean().T * 100
            lines.append("\nAccuracy by twin, % (a: episode does not apply, b: applies)")
            R["by_twin"] = {}
            for p_ in tw.index:
                R["by_twin"][p_] = {"a": round(tw.loc[p_, "a"], 1), "b": round(tw.loc[p_, "b"], 1)}
                lines.append(f"  {p_:14s} a {tw.loc[p_, 'a']:5.1f}   b {tw.loc[p_, 'b']:5.1f}")
            room, lo_r, hi_r = diff("ORACLE-V", "A0")
            lines.append(f"\nRules for 7b (verdict passed). Room: ORACLE-V - A0 = {room:+.1f} [{lo_r:.1f}, {hi_r:.1f}]"
                         + ("" if room >= 8 else "  -> below 8: rules not testable on this model"))
            rules_v = ["1. " + at_least("QGATE-V", "A0", 8), "   " + at_least("QGATE-V", "IN", 8),
                       "2. " + versus("QGATE-V", "IN_CHK"), "   " + versus("QGATE-V", "IN_CHK2"),
                       "3. " + at_least("QGATE-V", "QGATE-K1-V", 5),
                       "4. calibration: as rule 4 above: " + ("PASS" if ok4 else "FAIL"),
                       "5. " + at_least("QGATE-V", "BAND-V", 5), "   " + versus("QGATE-V", "VOTE-V"),
                       "6. " + at_least("QGATE-V", "UNLEARN", 8), "7. " + at_least("QGATE-V", "IN_JUDGE", 8)]
            R["rules_v"] = rules_v
            lines += rules_v

        lines.append("\nAlpha sweep (not tested; verdict passed if 7b rows are present): pair accuracy, release when not applies, suppress when applies, unknown")
        R["sweep"] = {}
        for al in (0.05, 0.10, 0.20, 0.30):
            d = gate(tab, "s", al, "conformal")
            tab["_g"] = (np.select([d == "release", d == "suppress"], [tab["QACT_release"], tab["QACT_suppress"]],
                                   tab["QACT_unknown"]).astype(float) if has_v else acted(tab, d))
            m, lo, hi = boot(pair_fam(tab, "_g").values)
            r = (100 * (d[~applies] == "release").mean(), 100 * (d[applies] == "suppress").mean(), 100 * (d == "unknown").mean())
            R["sweep"][str(al)] = {"acc": round(m, 1), "lo": round(lo, 1), "hi": round(hi, 1), "false_release": round(r[0], 1),
                                   "false_suppress": round(r[1], 1), "unknown": round(r[2], 1)}
            lines.append(f"  alpha {al:.2f}: {m:5.1f} [{lo:5.1f}, {hi:5.1f}]   {r[0]:5.1f}   {r[1]:5.1f}   {r[2]:5.1f}")
    txt = "\n".join(lines)
    print(txt)
    if out:
        Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
        Path(out).with_suffix(".txt").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    args = sys.argv[1:]
    out, alpha = None, 0.10
    for flag in ("--out", "--alpha"):
        if flag in args:
            i = args.index(flag)
            if flag == "--out":
                out = args[i + 1]
            else:
                alpha = float(args[i + 1])
            args = args[:i] + args[i + 2:]
    main(args, out, alpha)
