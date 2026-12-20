"""Figures for the ICML draft, read from the raw episode files. Writes paper/fig_*.pdf.

    python paper/make_figures.py

Design: one accent (blue) on the method, warm orange for the second model, everything else grey;
direct value labels; 95% intervals as thin whiskers; no gridlines heavier than hairlines.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bench"))
RNG = np.random.default_rng(0)

BLUE, ORANGE, GREY, INK, LIGHT = "#2563eb", "#ea580c", "#9ca3af", "#111827", "#e5e7eb"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7.5, "legend.fontsize": 7, "pdf.fonttype": 42,
                     "axes.edgecolor": "#6b7280", "axes.linewidth": 0.6})


def load(patterns):
    rows = []
    for p in patterns:
        for f in sorted((ROOT / "outputs").glob(p)):
            rows += [json.loads(l) for l in open(f, encoding="utf-8")]
    return rows


def pair_acc(rows):
    ok = defaultdict(dict)
    fam = {}
    for r in rows:
        ok[(r["pair_id"], r["seed"])][r["twin"]] = r["correct"]
        fam[r["pair_id"]] = r.get("family") or r["pair_id"].rsplit(".", 1)[0]  # sandbox rows: family = pair stem
    by_fam = defaultdict(list)
    for (pid, _s), d in ok.items():
        by_fam[fam[pid]].append(float(d.get("a", False) and d.get("b", False)))
    x = np.array([np.mean(v) for v in by_fam.values()])
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    m = x[RNG.integers(0, len(x), size=(10000, len(x)))].mean(1)
    return 100 * x.mean(), 100 * np.percentile(m, 2.5), 100 * np.percentile(m, 97.5)


def twin_rates(rows):
    a = [r for r in rows if r["twin"] == "a"]
    b = [r for r in rows if r["twin"] == "b"]
    fa = 100 * np.mean([not r["chose_default"] for r in a]) if a else np.nan
    mb = 100 * np.mean([r["chose_default"] for r in b]) if b else np.nan
    return fa, mb


def despine(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def dumbbell(ax, labels, s32, s7, hot, title):
    """Paired dots per row (32B blue, 7B orange), whiskers = 95% intervals, grey connector."""
    n = len(labels)
    y = np.arange(n)
    for i in range(n):
        a, b = s32[i], s7[i]
        lw = 1.6 if labels[i] in hot else 0.8
        ax.plot([min(a[0], b[0]), max(a[0], b[0])], [i, i], color=LIGHT, lw=3, zorder=1)
        for (m, lo, hi), col, dy in ((a, BLUE, 0), (b, ORANGE, 0)):
            if np.isnan(m):
                continue
            ax.plot([lo, hi], [i + dy, i + dy], color=col, lw=0.7, alpha=0.6, zorder=2)
            ax.scatter([m], [i + dy], s=28 if labels[i] in hot else 18, color=col, zorder=3,
                       edgecolor="white", linewidth=0.5)
        right = np.nanmax([a[2] if not np.isnan(a[2]) else 0, b[2] if not np.isnan(b[2]) else 0])
        fw = "bold" if labels[i] in hot else "normal"
        if not np.isnan(a[0]):
            ax.annotate(f"{a[0]:.0f}", (right, i), xytext=(4, 0), textcoords="offset points", ha="left", va="center",
                        color=BLUE, fontsize=6.5, fontweight=fw)
        if not np.isnan(b[0]):
            ax.annotate(f"{b[0]:.0f}", (right, i), xytext=(19, 0), textcoords="offset points", ha="left", va="center",
                        color=ORANGE, fontsize=6.5, fontweight=fw)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    for t, l in zip(ax.get_yticklabels(), labels):
        if l in hot:
            t.set_fontweight("bold"); t.set_color(INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 120); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("pair accuracy, %")
    ax.grid(axis="x", color=LIGHT, lw=0.5); ax.set_axisbelow(True)
    ax.set_title(title, loc="left", color=INK)
    despine(ax)


def fig_exp2():
    rows = load(["exp2_qwen2.5-32b-awq.jsonl", "exp2_qwen2.5-7b.jsonl", "exp3_qwen2.5-*.jsonl", "exp3c_qwen2.5-*.jsonl"])
    conds = ["A0", "HINT", "PR6", "PRX", "XU", "XD", "IN", "IN_RULE", "IN_JUDGE", "IN_GEN", "IN_CHK", "IN_CHK2"]
    names = {"A0": "plain agent", "HINT": "+ one-sentence hint", "PR6": "+ six domain principles",
             "PRX": "+ six unrelated principles", "XU": "+ episode, other principle", "XD": "+ episode, other domain",
             "IN": "+ same-domain episode", "IN_RULE": "+ episode as distilled lesson", "IN_JUDGE": "+ episode if judge says valid",
             "IN_GEN": "+ episode, think first", "IN_CHK": "+ episode, applicability check", "IN_CHK2": "+ check with unknown branch"}
    s32 = [pair_acc([r for r in rows if r["model"] == "qwen2.5-32b-awq" and r["cond"] == c]) for c in conds]
    s7 = [pair_acc([r for r in rows if r["model"] == "qwen2.5-7b" and r["cond"] == c]) for c in conds]
    fig, ax = plt.subplots(figsize=(3.4, 3.3))
    dumbbell(ax, [names[c] for c in conds], s32, s7, {names["IN_CHK"], names["IN_CHK2"]},
             "")
    ax.scatter([], [], color=BLUE, label="Qwen2.5-32B"); ax.scatter([], [], color=ORANGE, label="Qwen2.5-7B")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False, handletextpad=0.2, borderaxespad=0, columnspacing=0.8)
    ax.set_title("")
    fig.tight_layout(pad=0.3); fig.savefig(ROOT / "paper" / "fig_exp2.pdf"); plt.close(fig)


def fig_twins():
    """False alarms vs missed breaks: where each condition sits in the two failure directions."""
    rows = load(["exp2_qwen2.5-32b-awq.jsonl", "exp2_qwen2.5-7b.jsonl", "exp3_qwen2.5-*.jsonl"])
    conds = ["A0", "IN", "IN_CHK", "IN_CHK2"]
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    for model, col, lab in (("qwen2.5-32b-awq", BLUE, "32B"), ("qwen2.5-7b", ORANGE, "7B")):
        pts = []
        for c in conds:
            sub = [r for r in rows if r["model"] == model and r["cond"] == c]
            if sub:
                fa, mb = twin_rates(sub); pts.append((c, fa, mb))
        for c, fa, mb in pts:
            hot = c in ("IN_CHK", "IN_CHK2")
            ax.scatter(fa, mb, s=30 if hot else 16, color=col, edgecolor="white", linewidth=0.5, zorder=3)
            ax.annotate(c, (fa, mb), xytext=(3, 3), textcoords="offset points", fontsize=6,
                        color=col, fontweight="bold" if hot else "normal")
        order = {c: i for i, c in enumerate(["A0", "IN", "IN_CHK", "IN_CHK2"])}
        path = sorted([p for p in pts if p[0] in order], key=lambda p: order[p[0]])
        ax.plot([p[1] for p in path], [p[2] for p in path], color=col, lw=0.6, alpha=0.5, zorder=2)
    ax.set_xlabel("false alarms, % (twin a)")
    ax.set_ylabel("missed breaks, % (twin b)")
    ax.set_xlim(0, 80); ax.set_ylim(-1, 50)
    ax.annotate("ideal", (1, 0.3), fontsize=6.5, color=GREY)
    ax.set_title("Two failure directions", loc="left", color=INK)
    ax.grid(color=LIGHT, lw=0.5); ax.set_axisbelow(True); despine(ax)
    fig.tight_layout(pad=0.3); fig.savefig(ROOT / "paper" / "fig_twins.pdf"); plt.close(fig)


def fig_sandbox():
    rows = load(["sandbox_qwen2.5-32b-awq.jsonl", "sandbox_qwen2.5-7b.jsonl", "sandbox3_qwen2.5-32b-awq.jsonl"])
    groups = [("clean signal", ["NOPROBE", "PLAIN", "SIGNAL", "WARRANT"]),
              ("signal wrong 20%", ["SIGNAL_N20", "WARRANT_N20"]), ("signal wrong 40%", ["SIGNAL_N40", "WARRANT_N40"])]
    short = {"NOPROBE": "no probes", "PLAIN": "plain", "SIGNAL": "source named", "WARRANT": "warrant",
             "SIGNAL_N20": "source named", "WARRANT_N20": "warrant", "SIGNAL_N40": "source named", "WARRANT_N40": "warrant"}
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.3), gridspec_kw={"width_ratios": [4, 2, 2]}, sharey=True)
    for ax, (title, conds) in zip(axes, groups):
        x = np.arange(len(conds)); w = 0.36
        for j, (model, col, lab) in enumerate((("qwen2.5-32b-awq", BLUE, "Qwen2.5-32B"), ("qwen2.5-7b", ORANGE, "Qwen2.5-7B"))):
            vals = [pair_acc([r for r in rows if r["model"] == model and r["cond"] == c]) for c in conds]
            m = np.array([v[0] for v in vals]); lo = np.array([v[1] for v in vals]); hi = np.array([v[2] for v in vals])
            if np.all(np.isnan(m)):
                continue
            bars = ax.bar(x + (j - 0.5) * w, np.nan_to_num(m), width=w * 0.92, color=col, alpha=0.55, label=lab)
            if j == 0:
                for b_, c in zip(bars, conds):
                    b_.set_alpha(1.0 if c.startswith("SIGNAL") else 0.55)
            for i in range(len(conds)):
                if not np.isnan(m[i]):
                    ax.plot([x[i] + (j - 0.5) * w] * 2, [lo[i], hi[i]], color=INK, lw=0.6)
                    ax.text(x[i] + (j - 0.5) * w, hi[i] + 2, f"{m[i]:.0f}", ha="center", fontsize=6, color=col)
        ax.set_xticks(x); ax.set_xticklabels([short[c] for c in conds], rotation=0)
        ax.set_title(title, loc="left", color=INK); ax.set_ylim(0, 100); despine(ax)
        ax.grid(axis="y", color=LIGHT, lw=0.5); ax.set_axisbelow(True)
    axes[0].set_ylabel("pair accuracy, %"); axes[0].legend(frameon=False, loc="upper left")
    fig.tight_layout(pad=0.3, w_pad=0.8); fig.savefig(ROOT / "paper" / "fig_sandbox.pdf"); plt.close(fig)


def fig_live():
    """Slope chart: pair accuracy on real pages as the episode and the checks are added."""
    rows = load(["live_qwen2.5-32b-awq.jsonl", "live_qwen2.5-7b.jsonl", "live3_qwen2.5-*.jsonl"])
    conds = ["A0", "IN", "IN_GEN", "IN_CHK", "IN_CHK2"]
    names = ["plain", "+ stale\nepisode", "+ think\nfirst", "+ check", "+ unknown\nbranch"]

    def pacc(sub):
        ok = defaultdict(dict)
        for r in sub:
            if not r.get("single"):
                ok[(r["pair_id"], r["seed"])][r["twin"]] = r["correct"]
        return 100 * np.mean([d.get("a", False) and d.get("b", False) for d in ok.values()]) if ok else np.nan

    fig, ax = plt.subplots(figsize=(3.4, 2.2))
    for model, col, lab in (("qwen2.5-32b-awq", BLUE, "Qwen2.5-32B"), ("qwen2.5-7b", ORANGE, "Qwen2.5-7B")):
        v = [pacc([r for r in rows if r["model"] == model and r["cond"] == c]) for c in conds]
        ax.plot(range(len(conds)), v, color=col, lw=1.4, marker="o", ms=4, label=lab)
        for i, val in enumerate(v):
            if not np.isnan(val):
                ax.text(i, val + 4 if col == BLUE else val - 9, f"{val:.0f}", ha="center", fontsize=6.5, color=col)
    ax.set_xticks(range(len(conds))); ax.set_xticklabels(names)
    ax.set_ylim(0, 108); ax.set_ylabel("pair accuracy, %")
    ax.set_title("Real pages: 4 pairs x 5 seeds", loc="left", color=INK)
    ax.legend(frameon=False, loc="lower left"); despine(ax)
    ax.grid(axis="y", color=LIGHT, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3); fig.savefig(ROOT / "paper" / "fig_live.pdf"); plt.close(fig)


if __name__ == "__main__":
    fig_exp2(); fig_twins(); fig_sandbox(); fig_live(); print("figures written")
