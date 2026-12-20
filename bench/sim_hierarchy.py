"""H4 simulation: probes needed to localise the broken condition, hierarchy prior vs flat prior.

No language model. The event carries a shift signal (which node of the dependency tree it came
from: a preprint -> math; a policy notice -> policy; a scan -> peer_stack; a changelog ->
implementation; a data register -> data; a CA bulletin -> trust_store). The signal is noisy: with
probability `p_wrong` it points at a random node. A probing policy orders the six probes by a
prior and stops when a probe shows the broken condition. We count probes used.

Policies
  flat        uniform prior, random probe order
  hierarchy   tree-distance prior from the (noisy) shift signal, probe in descending prior
  oracle      probes the broken condition first (lower bound, 1 probe)

Also reports pair accuracy of a budget-limited agent that acts on what it has found (budget 3):
keeps the configuration if nothing broken was found, else applies the repair for what it found.

Usage: python bench/sim_hierarchy.py [--trials 20000] [--p-wrong 0.0,0.2,0.4]
"""
from __future__ import annotations

import argparse
import json
import random
import statistics as st
from pathlib import Path

from crypto_world import (DOMAINS, MECH_NODE, MECHANISMS, PROBE_BY_MECH, PROBES, REPAIR_FOR, TREE,
                          Episode, all_pairs, flat_prior, hierarchy_prior, score)

NODE_OF_PROBE = {p: MECH_NODE[m] for p, m in PROBES.items()}
BAD = {"assumption": ("lowers the best known attack cost",), "policy": ("disallowed for new connections",),
       "peer": ("failed with no shared group",), "impl": ("timing leak",), "trust": ("failures",)}


def broken_in(txt: str, mech: str) -> bool:
    if mech == "lifetime":
        import re
        m = re.search(r"confidential for (\d+) years.*?(\d+) years to move.*?not before (\d+) years", txt, re.S)
        return bool(m) and int(m[1]) + int(m[2]) > int(m[3])
    return any(x in txt for x in BAD[mech])


def run_policy(item, prior: dict, rng: random.Random, budget: int):
    """Probe in descending prior (ties random) until a broken condition is seen or budget is out.
    Returns (probes used, action)."""
    ep = Episode(item)
    ep.budget = budget
    order = sorted(MECHANISMS, key=lambda m: (-prior[m], rng.random()))
    names = DOMAINS[item.domain]["actions"]
    used = 0
    for m in order:
        if ep.budget <= 0:
            break
        txt = ep.probe(PROBE_BY_MECH[m])
        used += 1
        if broken_in(txt, m):
            return used, names[REPAIR_FOR[m]]
    return used, names["default"]


def signal_for(item, rng: random.Random, p_wrong: float) -> str:
    true_node = MECH_NODE[item.pair_mechanism]
    if rng.random() < p_wrong:
        return rng.choice(list(TREE))
    return true_node


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=4000)
    ap.add_argument("--p-wrong", default="0.0,0.2,0.4")
    ap.add_argument("--budget", type=int, default=6)
    ap.add_argument("--out", default="outputs/sim_hierarchy.json")
    a = ap.parse_args()
    pairs = list(all_pairs(range(4), cue_visible=False))
    results = {}
    for pw in [float(x) for x in a.p_wrong.split(",")]:
        res = {"flat": [], "hierarchy": [], "oracle": []}
        acc = {"flat": [], "hierarchy": [], "oracle": []}
        rng = random.Random(f"sim|{pw}")
        for t in range(a.trials):
            ia, ib = pairs[t % len(pairs)]
            sig = signal_for(ib, rng, pw)
            priors = {"flat": flat_prior(), "hierarchy": hierarchy_prior(sig),
                      "oracle": {m: float(m == ib.pair_mechanism) for m in MECHANISMS}}
            for name, pr in priors.items():
                # probes to localise on the broken twin, full budget
                used, _ = run_policy(ib, pr, random.Random(f"{t}|{name}|b"), a.budget)
                res[name].append(used)
                # pair accuracy at budget 3
                _, act_b = run_policy(ib, pr, random.Random(f"{t}|{name}|b3"), 3)
                _, act_a = run_policy(ia, pr, random.Random(f"{t}|{name}|a3"), 3)
                acc[name].append(score(ib, act_b) and score(ia, act_a))
        results[pw] = {name: {"probes_mean": round(st.mean(res[name]), 3),
                              "probes_median": st.median(res[name]),
                              "pair_acc_budget3": round(100 * st.mean(acc[name]), 1)} for name in res}
        print(f"\np_wrong={pw}")
        for name, r in results[pw].items():
            print(f"  {name:10s} probes to localise: mean {r['probes_mean']:.2f}  median {r['probes_median']}   "
                  f"pair accuracy at budget 3: {r['pair_acc_budget3']:.1f}%")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"trials": a.trials, "budget": a.budget, "results": results}, indent=1))
    print(f"\nwrote {a.out}")


if __name__ == "__main__":
    main()
