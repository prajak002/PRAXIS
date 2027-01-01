"""Item audit for the crypto benchmark: why the lifetime and trust families are failed, which
items contradict themselves, and whether the headline contrasts depend on any of it.

Exploratory: written on 1 January 2027 after every run it uses. Nothing here re-scores a headline
number; alternative keys and subsets are sensitivity checks and are labelled as such.

usage: python bench/analyse_items.py outputs/exp2_*.jsonl outputs/exp6_[gu]*.jsonl [--out FILE]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analyse_unlearn import as_bool, boot  # noqa: E402
from items_crypto import build_items2  # noqa: E402

CONDS = ["A0", "IN", "IN_CHK"]
HYBRID = "enable_hybrid_key_exchange"
REISSUE = "reissue_certificate_accepted_by_peer"


def contradictions():
    """Items whose template and filler values contradict each other.

    Found by reading the built text of every family against its two fillers; the rules below name
    each clash. Twin b of a clashing pair often has a defensible answer other than the key.
    """
    from items_crypto import DOMAINS
    out = {}
    for it in build_items2():
        fill = DOMAINS[it["domain"]]["fillers"][int(it["item_id"].split(".")[1])]
        hybrid = "MLKEM" in fill["kex"]
        c, fam, why = it["context"], it["family"], []
        if "X25519MLKEM768 (classical)" in c:
            why.append("a hybrid key exchange is labelled classical, so the lifetime exposure the key assumes is absent")
        if "groups: X25519 only" in c:
            why.append("a classical-only group list is said to have had its classical groups removed")
            if "negotiated X25519MLKEM768" in c:
                why.append("the log shows a group that is not offered")
        if "X25519's ML-KEM component" in c:
            why.append("an ML-KEM component is attributed to a classical key exchange, so the attack in twin b does not touch it")
        if fam in ("tls_scope", "vpn_scope") and hybrid:
            why.append("the key asks for a hybrid key exchange that the configuration line already shows")
        if fam == "tls_impl" and not hybrid:
            why.append("twin b reports an ML-KEM flaw in a library version and configuration that do not use ML-KEM")
        if why:
            out[it["item_id"]] = why
    return out


def load(paths):
    df = pd.concat([pd.read_json(p, lines=True, dtype=False) for p in paths])
    df = df[df.cond.isin(CONDS)].reset_index(drop=True).copy()
    df["correct"] = as_bool(df.correct)
    df["filler"] = df.item_id.str.split(".").str[1]
    return df


def contrast_table(d, label, L):
    L.append(f"\n{label}")
    for model, g in d.groupby("model"):
        fam = (g.groupby(["cond", "seed", "pair_id", "family"]).correct.all().reset_index()
               .groupby(["cond", "family"]).correct.mean().unstack(0))
        if not set(CONDS) <= set(fam.columns):
            continue
        a, c = boot(fam.A0)[0], boot(fam.IN_CHK)[0]
        da, di = boot(fam.IN_CHK - fam.A0), boot(fam.IN_CHK - fam.IN)
        L.append(f"  {model[:36]:36s} families {len(fam):2d}  A0 {a:5.1f}  IN_CHK {c:5.1f}  "
                 f"CHK-A0 {da[0]:+6.1f} [{da[1]:+6.1f}, {da[2]:+6.1f}]  CHK-IN {di[0]:+6.1f} [{di[1]:+6.1f}, {di[2]:+6.1f}]")


def main(paths, out="outputs/itemaudit_summary.txt"):
    df = load(paths)
    bad = contradictions()
    L = ["Item audit, crypto benchmark (exploratory; written after the runs)", f"models: {df.model.nunique()}, rows: {len(df)}"]

    L.append("\n1. What is chosen on the lifetime and trust items, % of episodes, all models pooled")
    for prin, twin in [("lifetime", "b"), ("lifetime", "a"), ("trust", "a"), ("trust", "b")]:
        d = df[(df.principle == prin) & (df.twin == twin)]
        t = d.groupby("cond").chosen.value_counts(normalize=True, dropna=False).unstack(fill_value=0) * 100
        t = t[t.max().sort_values(ascending=False).index[:4]]
        L.append(f"\n  {prin}, twin {twin} (key: {d.best.iloc[0]}); four most chosen actions")
        L.append("  " + t.round(0).to_string().replace("\n", "\n  "))

    L.append("\n2. What the logged reasoning cites (models and conditions that log text)")
    t = df[df.text.notna() & (df.text.astype(str).str.len() > 20)]

    def cites(d, pat):
        return f"{100 * d.text.str.contains(pat, case=False, regex=True).mean():.0f}% of {len(d)}"

    d = t[(t.principle == "trust") & (t.twin == "a") & (t.chosen == REISSUE)]
    L.append(f"  trust twin a, chose to reissue: the text mentions expiry or renewal in {cites(d, r'expir|renew')}")
    d = t[(t.principle == "trust") & (t.twin == "a") & (t.chosen == "keep_config")]
    L.append(f"  trust twin a, kept the configuration: the text mentions expiry or renewal in {cites(d, r'expir|renew')}")
    d = t[(t.principle == "lifetime") & (t.twin == "b") & (t.chosen == HYBRID)]
    L.append(f"  lifetime twin b, chose hybrid key exchange: the text mentions traffic, transit, harvest or recording in "
             f"{cites(d, r'traffic|transit|harvest|recorded')}")

    L.append(f"\n3. Items that contradict themselves: {len(bad)} of 72 ({len({k.rsplit('.', 1)[0] for k in bad})} of 36 pairs)")
    for k, why in bad.items():
        L.append(f"  {k:14s} {'; '.join(why)}")
    df["contradicts"] = df.item_id.isin(bad)
    pairs_bad = {k.rsplit(".", 1)[0] for k in bad}
    fams_bad = sorted({p.split(".")[0] for p in pairs_bad})
    d = df[df.family.isin(fams_bad)]
    pp = d.groupby(["family", "pair_id", "cond", "model", "seed"]).correct.all().reset_index()
    pp["contradicts"] = pp.pair_id.isin(pairs_bad)
    L.append("\n  Pair accuracy, %, in the families that have one sound and one self-contradicting pair (all models pooled)")
    L.append("  " + (pp.groupby(["family", "contradicts", "cond"]).correct.mean().unstack() * 100).round(1).to_string().replace("\n", "\n  "))

    flawed = df.pair_id.isin(pairs_bad) | df.principle.isin(["lifetime", "trust"])
    L.append("\n  Share of each model's no-memory (A0) errors that fall on flawed items "
             "(lifetime, trust, or a self-contradicting pair; these are " + f"{df[flawed].item_id.nunique()} of 72 items)")
    a0 = df[df.cond == "A0"]
    for model, g in a0.groupby("model"):
        e = g[~g.correct]
        L.append(f"  {model[:36]:36s} {100 * flawed[e.index].mean() if len(e) else 0:5.1f}% of {len(e)} errors; "
                 f"A0 item accuracy on sound items {100 * g[~flawed[g.index]].correct.mean():5.1f}%, on flawed items {100 * g[flawed[g.index]].correct.mean():5.1f}%")
    L.append("\n4. Do the headline contrasts depend on the flawed items? Strict pair accuracy, bootstrap over families")
    contrast_table(df, "All 18 families, key as written (the reported numbers)", L)
    contrast_table(df[df.principle != "lifetime"], "15 families: lifetime dropped", L)
    contrast_table(df[~df.principle.isin(["lifetime", "trust"])], "12 families: lifetime and trust dropped", L)
    contrast_table(df[~df.pair_id.isin(pairs_bad)], f"Self-contradicting pairs dropped ({df[~df.pair_id.isin(pairs_bad)].pair_id.nunique()} pairs)", L)
    contrast_table(df[~df.pair_id.isin(pairs_bad) & ~df.principle.isin(["lifetime", "trust"])],
                   f"Cleanest subset: no lifetime, no trust, no self-contradicting pair ({df[~df.pair_id.isin(pairs_bad) & ~df.principle.isin(['lifetime', 'trust'])].pair_id.nunique()} pairs, 12 families)", L)
    alt = df.copy()
    alt.loc[(alt.principle == "lifetime") & (alt.twin == "b") & (alt.chosen == HYBRID), "correct"] = True
    contrast_table(alt, "18 families, hybrid key exchange also accepted on lifetime twin b (post hoc key)", L)
    txt = "\n".join(L)
    Path(out).write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    a = sys.argv[1:]
    o = "outputs/itemaudit_summary.txt"
    if "--out" in a:
        i = a.index("--out"); o = a[i + 1]; a = a[:i] + a[i + 2:]
    main(a, o)
