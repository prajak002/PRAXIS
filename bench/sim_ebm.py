"""Experiment 5: the energy-based applicability module, without a language model.

Runs 5a to 5e of research/exp5_design.md and writes outputs/sim_ebm.json.

Usage: python bench/sim_ebm.py [--only 5a,5b,5c,5d,5e] [--seeds 5]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent))
from crypto_world import MECHANISMS, PROBES, evidence, make_pair  # noqa: E402
from ebm import (DEFAULT, M, NOLOAD, choose_probe, decide, make, noisy_signal, readings, sample_world,  # noqa: E402
                 training_set, utilities)
from sim_hierarchy import broken_in  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
T = torch.tensor


def run_agent(rng, policy="model", model=None, mode="fixed", n_pairs=500, rho=0.1, p_wrong=0.2, abstain=0.0,
              barrier=0.0, budget=3, mechs=None) -> dict:
    """Budget-limited agent on matched twins. Returns pair accuracy, false alarms on a, missed breaks on b."""
    mech = np.repeat(np.arange(M) if mechs is None else np.asarray(mechs), n_pairs)
    n = len(mech)
    sig = noisy_signal(rng, mech, p_wrong)
    order = np.argsort(rng.random((n, M)), axis=1)
    for i in range(n):                                   # fixed mode: signalled source first
        o = order[i].tolist()
        o.remove(sig[i])
        order[i] = [sig[i]] + o
    rows, right, probes = np.arange(n), {}, []
    acts = {}
    for twin, broken in (("a", np.zeros(n, bool)), ("b", np.ones(n, bool))):
        _, state, _ = sample_world(rng, n, 0.0, mech, broken)
        read = readings(rng, state, rho, abstain)
        verd, seen, done, used = np.zeros((n, M)), np.zeros((n, M), bool), np.zeros(n, bool), np.zeros(n)
        for _ in range(budget):
            if mode == "energy":
                pick = choose_probe(model, T(verd, dtype=torch.float32), T(sig), T(~seen), barrier).numpy()
            else:
                unseen = ~np.take_along_axis(seen, order, 1)
                pick = np.where(unseen.any(1), order[rows, unseen.argmax(1)], -1)
                pick = np.where((verd == -1).any(1), -1, pick)          # a break was found: stop
            done |= pick < 0
            live = ~done
            used += live
            load = live & (rng.random(n) >= NOLOAD)
            verd[rows[load], pick[load]] = read[rows[load], pick[load]]
            seen[rows[load], pick[load]] = True
        if policy == "model":
            act = decide(utilities(model, T(verd, dtype=torch.float32), T(sig)), barrier).numpy()
        else:
            found = (verd == -1).any(1)
            act = np.where(found, 1 + (verd == -1).argmax(1), DEFAULT)
            if policy == "rule_change":                  # unknown at the signalled source means change
                act = np.where(~found & (verd[rows, sig] == 0), 1 + sig, act)
        acts[twin] = act
        probes.append(used.mean())
    ok = (acts["a"] == DEFAULT) & (acts["b"] == 1 + mech)
    return {"pair": float(100 * ok.mean()), "false_alarm": float(100 * (acts["a"] != DEFAULT).mean()),
            "missed_break": float(100 * (acts["b"] == DEFAULT).mean()), "probes": float(np.mean(probes))}


def ms(vals) -> dict:
    v = np.array(vals, dtype=float)
    lo, hi = (np.percentile(v, [2.5, 97.5]) if len(v) > 1 else (v[0], v[0]))
    return {"mean": round(float(v.mean()), 1), "lo": round(float(lo), 1), "hi": round(float(hi), 1)}


def ms100(mean, bs) -> dict:
    return {"mean": round(float(100 * mean), 1), "lo": round(float(100 * np.percentile(bs, 2.5)), 1),
            "hi": round(float(100 * np.percentile(bs, 97.5)), 1)}


def fit(kind, seed, N=1000, K=16, rho=0.1, p_wrong=0.2, abstain=0.0, mechs=None, model=None, steps=2000):
    rng = np.random.default_rng(1000 + seed)
    verd, sig, act, y = training_set(rng, N, rho, p_wrong, abstain, mechs)
    torch.manual_seed(seed)
    model = model or make(kind, K, seed)
    return model.fit(model.enc(verd, sig, act), y, steps=steps)


def exp_5a(seeds):
    out = {}
    for N in (100, 300, 1000, 3000, 10000):
        for kind in ("bm", "rbm", "dam2", "dam3", "dam4", "knn"):
            for mode in ("fixed", "energy"):
                if kind == "knn" and mode == "energy":
                    continue
                r = [run_agent(np.random.default_rng(s), model=fit(kind, s, N), mode=mode) for s in range(seeds)]
                out[f"{kind}|{mode}|{N}"] = {k: ms([x[k] for x in r]) for k in r[0]} | {"raw": [x["pair"] for x in r]}
                print(f"5a N={N:<6} {kind:<5} {mode:<6} pair {out[f'{kind}|{mode}|{N}']['pair']}", flush=True)
    for pol in ("rule_keep", "rule_change"):
        r = [run_agent(np.random.default_rng(s), policy=pol) for s in range(seeds)]
        out[pol] = {k: ms([x[k] for x in r]) for k in r[0]}
        print("5a", pol, out[pol]["pair"])
    for other in ("bm", "rbm", "dam2", "knn"):               # paired differences, DAM4 minus other, N = 1000
        d = np.array(out["dam4|fixed|1000"]["raw"]) - np.array(out[f"{other}|fixed|1000"]["raw"])
        out[f"diff dam4-{other}"] = ms(d)
        print(f"5a dam4 - {other} at N=1000, fixed: {out[f'diff dam4-{other}']}")
    return out


def exp_5b(seeds):
    out, kw = {}, dict(rho=0.1, p_wrong=0.2, abstain=0.3)
    for kind in ("dam4", "kg-dam4"):
        models = [fit(kind, s, abstain=0.3) for s in range(seeds)]
        for B in (0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6):
            r = [run_agent(np.random.default_rng(s), model=models[s], barrier=B, **kw) for s in range(seeds)]
            o = out[f"{kind} B={B}"] = {k: ms([x[k] for x in r]) for k in r[0]}
            print(f"5b {kind:<8} B={B:<5} fa {o['false_alarm']['mean']:5.1f}  mb {o['missed_break']['mean']:5.1f}  pair {o['pair']['mean']:5.1f}")
    for pol in ("rule_keep", "rule_change"):
        r = [run_agent(np.random.default_rng(s), policy=pol, **kw) for s in range(seeds)]
        out[pol] = {k: ms([x[k] for x in r]) for k in r[0]}
        print(f"5b {pol:<12} fa {out[pol]['false_alarm']['mean']:5.1f}  mb {out[pol]['missed_break']['mean']:5.1f}"
              f"  pair {out[pol]['pair']['mean']:5.1f}")
    return out


def exp_5c(seeds):
    out = {}
    for K in (2, 4, 8, 16, 32, 64):
        r = [run_agent(np.random.default_rng(s), model=fit("dam4", s, K=K))["pair"] for s in range(seeds)]
        out[f"K={K}"] = ms(r) | {"floats": K * 22, "raw": r}
        print(f"5c K={K:<3} pair {out[f'K={K}']}")
    r = [run_agent(np.random.default_rng(s), model=fit("knn", s))["pair"] for s in range(seeds)]
    out["knn all 1000 episodes"] = ms(r) | {"floats": 1000 * 21}
    out["diff K8-K64"] = ms(np.array(out["K=8"]["raw"]) - np.array(out["K=64"]["raw"]))
    print("5c knn", out["knn all 1000 episodes"], "K8-K64", out["diff K8-K64"])
    return out


def exp_5f(seeds):
    out = {}
    for N in (30, 100, 300, 1000, 3000):
        for kind, mode in (("dam4", "fixed"), ("kg-bm", "fixed"), ("kg-rbm", "fixed"), ("kg-dam4", "fixed"),
                           ("kg-dam4", "energy")):
            r = [run_agent(np.random.default_rng(s), model=fit(kind, s, N), mode=mode) for s in range(seeds)]
            out[f"{kind}|{mode}|{N}"] = {k: ms([x[k] for x in r]) for k in r[0]} | {"raw": [x["pair"] for x in r]}
            o = out[f"{kind}|{mode}|{N}"]
            print(f"5f N={N:<5} {kind:<8} {mode:<6} pair {o['pair']}  fa {o['false_alarm']['mean']}  mb {o['missed_break']['mean']}",
                  flush=True)
    for a, b in (("kg-dam4", "dam4"), ("kg-dam4", "kg-bm"), ("kg-dam4", "kg-rbm")):
        d = np.array(out[f"{a}|fixed|1000"]["raw"]) - np.array(out[f"{b}|fixed|1000"]["raw"])
        out[f"diff {a}-{b}"] = ms(d)
        print(f"5f {a} - {b} at N=1000: {out[f'diff {a}-{b}']}")
    r = [run_agent(np.random.default_rng(s), policy="rule_keep") for s in range(seeds)]
    out["rule_keep"] = {k: ms([x[k] for x in r]) for k in r[0]}
    print("5f rule_keep", out["rule_keep"]["pair"])
    for kind in ("dam4", "kg-bm", "kg-dam4"):               # zero-shot: each mechanism held out once
        held, seen = [], []
        for h in range(M):
            rest = [m for m in range(M) if m != h]
            model = fit(kind, h, 1000, mechs=rest)
            held.append(run_agent(np.random.default_rng(h), model=model, mechs=[h])["pair"])
            seen.append(run_agent(np.random.default_rng(h), model=model, mechs=rest, n_pairs=100)["pair"])
        out[f"zero-shot {kind}"] = {"held-out": ms(held), "seen": ms(seen), "by mechanism": [round(x, 1) for x in held]}
        print(f"5f zero-shot {kind:<8} held-out {ms(held)}  seen {ms(seen)}  per mechanism {[round(x, 1) for x in held]}")
    return out


def exp_5g(seeds):
    from ebm import training_set as ts
    out = {}
    for kind in ("kg-dam4", "dam4"):
        res = {"alone": [], "federated": [], "pooled": []}
        for s in range(seeds):
            data = [ts(np.random.default_rng(5000 + 10 * s + i), 200, 0.1, 0.2, mechs=[i, (i + 1) % M]) for i in range(M)]
            train = lambda m, d, steps: m.fit(m.enc(*d[:3]), d[3], steps=steps)  # noqa: E731
            ev = lambda m: run_agent(np.random.default_rng(s), model=m, n_pairs=200)["pair"]  # noqa: E731
            torch.manual_seed(s)
            res["alone"].append(float(np.mean([ev(train(make(kind, 16, s), d, 2000)) for d in data])))
            glob = make(kind, 16, s)
            for _ in range(10):
                states = []
                for d in data:
                    m = make(kind, 16, s)
                    m.load_state_dict(glob.state_dict())
                    states.append(train(m, d, 200).state_dict())
                glob.load_state_dict({k: torch.stack([st[k] for st in states]).mean(0) for k in states[0]})
            res["federated"].append(ev(glob))
            pooled = tuple(torch.cat([d[j] for d in data]) for j in range(4))
            res["pooled"].append(ev(train(make(kind, 16, s), pooled, 2000)))
        out[kind] = {k: ms(v) for k, v in res.items()}
        out[kind]["federated-alone"] = ms(np.array(res["federated"]) - np.array(res["alone"]))
        out[kind]["federated-pooled"] = ms(np.array(res["federated"]) - np.array(res["pooled"]))
        print(f"5g {kind}: {out[kind]}", flush=True)
    return out


def exp_5x(seeds):
    """Exploratory, not pre-registered: does a barrier remove the seed-to-seed collapses of 5f and 5g?"""
    from ebm import training_set as ts
    out = {}
    for N in (100, 1000):
        models = [fit("kg-bm", s, N) for s in range(seeds)]
        for B in (0.0, 0.1, 0.2):
            r = [run_agent(np.random.default_rng(s), model=models[s], barrier=B) for s in range(seeds)]
            o = out[f"kg-bm N={N} B={B}"] = {k: ms([x[k] for x in r]) for k in r[0]} | {"seeds": [round(x["pair"], 1) for x in r]}
            print(f"5x kg-bm N={N:<5} B={B}: pair {o['pair']}  fa {o['false_alarm']['mean']}  mb {o['missed_break']['mean']}  seeds {o['seeds']}")
    res = {"alone": [], "federated": [], "pooled": []}
    for s in range(seeds):
        data = [ts(np.random.default_rng(5000 + 10 * s + i), 200, 0.1, 0.2, mechs=[i, (i + 1) % M]) for i in range(M)]
        train = lambda m, d, steps: m.fit(m.enc(*d[:3]), d[3], steps=steps)  # noqa: E731
        ev = lambda m: run_agent(np.random.default_rng(s), model=m, n_pairs=200, barrier=0.1)["pair"]  # noqa: E731
        res["alone"].append(float(np.mean([ev(train(make("kg-bm", 16, s), d, 2000)) for d in data])))
        glob = make("kg-bm", 16, s)
        for _ in range(10):
            states = []
            for d in data:
                m = make("kg-bm", 16, s)
                m.load_state_dict(glob.state_dict())
                states.append(train(m, d, 200).state_dict())
            glob.load_state_dict({k: torch.stack([st[k] for st in states]).mean(0) for k in states[0]})
        res["federated"].append(ev(glob))
        res["pooled"].append(ev(train(make("kg-bm", 16, s), tuple(torch.cat([d[j] for d in data]) for j in range(4)), 2000)))
    out["federated kg-bm B=0.1"] = {k: ms(v) for k, v in res.items()} | {
        "federated-alone": ms(np.array(res["federated"]) - np.array(res["alone"])),
        "federated-pooled": ms(np.array(res["federated"]) - np.array(res["pooled"]))}
    print("5x federated kg-bm B=0.1:", out["federated kg-bm B=0.1"])
    return out


# ---------------- 5d: replay on logged sandbox episodes ----------------

SOURCE_MECH = list(MECHANISMS)


def named_source(row) -> int:
    """The source kind the episode's event line named (reconstructs run_sandbox.py's noise draw)."""
    cond, mech = row["cond"], MECHANISMS.index(row["mechanism"])
    if "_N" not in cond:
        return mech
    h = int(hashlib.sha256(f"{row['item_id'][:-2]}|{row['seed']}".encode()).hexdigest(), 16)
    if (h % 100) < int(cond.split("_N")[1]):
        others = [m for m in range(M) if m != mech]
        return others[(h // 100) % len(others)]
    return mech


def replay_verdicts(row) -> np.ndarray:
    a, b = make_pair(row["domain"], row["mechanism"], int(row["item_id"].split("-")[-2]), cue_visible=False)
    item, verd, k = (a if row["twin"] == "a" else b), np.zeros(M), 0
    for p in row["probes"]:
        if p not in PROBES or k >= 3:                    # unknown tool name or budget spent: nothing was returned
            continue
        txt = evidence(item, p, salt=k)
        k += 1
        if "did not load" not in txt:
            m = MECHANISMS.index(PROBES[p])
            verd[m] = -1 if broken_in(txt, PROBES[p]) else 1
    return verd


def boot_pairs(df_rows, key, n_boot=2000, seed=0):
    """Strict pair accuracy with a bootstrap over the 18 families (domain x mechanism)."""
    fam = {}
    for r in df_rows:
        fam.setdefault((r["domain"], r["mechanism"]), {}).setdefault((r["pair_id"], r["seed"]), {})[r["twin"]] = r[key]
    per = np.array([np.mean([v.get("a", False) and v.get("b", False) for v in f.values()]) for f in fam.values()])
    rng = np.random.default_rng(seed)
    bs = [per[rng.integers(len(per), size=len(per))].mean() for _ in range(n_boot)]
    return ms100(per.mean(), bs), per


def exp_5d(_seeds):
    out = {}
    model, kg = fit("dam4", 0, N=3000, rho=0.0), fit("kg-dam4", 0, N=3000, rho=0.0)
    from crypto_world import DOMAINS, KINDS
    for f in ("sandbox_qwen2.5-32b-awq.jsonl", "sandbox3_qwen2.5-32b-awq.jsonl", "sandbox_qwen2.5-7b.jsonl"):
        rows = [json.loads(line) for line in open(ROOT / "outputs" / f, encoding="utf-8")]
        for r in rows:
            verd = replay_verdicts(r)
            act_names = [DOMAINS[r["domain"]]["actions"][k] for k in KINDS]
            rule = (1 + int((verd == -1).argmax())) if (verd == -1).any() else DEFAULT
            r["rule_ok"] = act_names[rule] in r["best"]
            sig = named_source(r) if r["cond"].split("_N")[0] in ("SIGNAL", "WARRANT") else -1
            v = T(verd[None], dtype=torch.float32)
            r["ebm_ok"] = act_names[int(decide(utilities(model, v, T([sig])))[0])] in r["best"]
            r["kg_ok"] = act_names[int(decide(utilities(kg, v, T([sig])))[0])] in r["best"]
            r["llm_ok"] = bool(r["correct"])
        for cond in sorted({r["cond"] for r in rows}):
            sub = [r for r in rows if r["cond"] == cond]
            res = {}
            for key in ("llm_ok", "rule_ok", "ebm_ok", "kg_ok"):
                res[key], per = boot_pairs(sub, key)
                res[key + "_per"] = per
            rng = np.random.default_rng(1)
            d = res["rule_ok_per"] - res["llm_ok_per"]
            bs = [d[rng.integers(len(d), size=len(d))].mean() for _ in range(2000)]
            nolife = [r for r in sub if r["mechanism"] != "lifetime"]
            out[f"{rows[0]['model']}|{cond}"] = {
                "llm": res["llm_ok"], "reader+rule": res["rule_ok"], "reader+dam4": res["ebm_ok"], "reader+kg-dam4": res["kg_ok"],
                "rule-llm": ms100(d.mean(), bs),
                "no lifetime": {"llm": boot_pairs(nolife, "llm_ok")[0]["mean"],
                                "reader+rule": boot_pairs(nolife, "rule_ok")[0]["mean"]}}
            o = out[f"{rows[0]['model']}|{cond}"]
            print(f"5d {rows[0]['model']:<16} {cond:<12} llm {o['llm']['mean']:5.1f}  reader+rule {o['reader+rule']['mean']:5.1f}"
                  f"  reader+dam4 {o['reader+dam4']['mean']:5.1f}  reader+kg {o['reader+kg-dam4']['mean']:5.1f}  diff {o['rule-llm']}  no-lifetime {o['no lifetime']}")
    return out


# ---------------- 5e: a condition that breaks and comes back ----------------

def stream(rng, runs, steps=400, hazard=0.03, rho=0.2):
    flips = rng.random((runs, steps)) < hazard
    truth = np.cumsum(flips, 1) % 2                      # 1 = broken
    e = np.where(truth == 1, 1, -1)
    return truth, np.where(rng.random((runs, steps)) < rho, -e, e)


def track(kind, e, p, hazard=0.03, rho=0.2):
    runs, steps = e.shape
    est, s, cur = np.zeros((runs, steps), int), np.zeros(runs), np.zeros(runs, int)
    m = -np.ones(runs)
    post = np.full(runs, 0.0)                            # P(broken)
    for t in range(steps):
        x = e[:, t]
        if kind == "memoryless":
            cur = (x > 0).astype(int)
        elif kind == "average":
            s = (1 - p[0]) * s + p[0] * x
            cur = (s > 0).astype(int)
        elif kind == "average+hysteresis":
            s = (1 - p[0]) * s + p[0] * x
            cur = np.where(s > p[1], 1, np.where(s < -p[1], 0, cur))
        elif kind == "double well":                      # F(m) = m^4/4 - m^2/2 - kappa * x * m
            for _ in range(p[1]):
                m = m - 0.2 * (m ** 3 - m - p[0] * x)
            cur = (m > 0).astype(int)
        elif kind == "hmm":
            prior = post * (1 - hazard) + (1 - post) * hazard
            like1 = np.where(x > 0, 1 - rho, rho)
            post = prior * like1 / (prior * like1 + (1 - prior) * (1 - like1))
            cur = (post > 0.5).astype(int)
        est[:, t] = cur
    return est


GRIDS = {"memoryless": [()], "hmm": [()],
         "average": [(a,) for a in (0.1, 0.2, 0.3, 0.5)],
         "average+hysteresis": [(a, th) for a in (0.1, 0.2, 0.3, 0.5) for th in (0.1, 0.2, 0.3, 0.5)],
         "double well": [(k, j) for k in (0.3, 0.4, 0.5, 0.7, 1.0, 1.5) for j in (1, 2, 4)]}


def exp_5e(_seeds):
    out = {}
    tune_truth, tune_e = stream(np.random.default_rng(10), 100)
    truth, e = stream(np.random.default_rng(11), 400)
    for kind, grid in GRIDS.items():
        best = max(grid, key=lambda p: (track(kind, tune_e, p) == tune_truth).mean())
        est = track(kind, e, best)
        acc = (est == truth).mean(1)
        sw = (np.diff(est, axis=1) != 0).sum() / max(1, (np.diff(truth, axis=1) != 0).sum())
        out[kind] = {"params": list(best), "accuracy": ms(100 * acc) | {"se": round(100 * acc.std() / len(acc) ** 0.5, 2)},
                     "state changes per true flip": round(float(sw), 2), "raw": (100 * acc).tolist()}
        print(f"5e {kind:<20} params {best}  acc {100 * acc.mean():5.1f} (se {out[kind]['accuracy']['se']})  changes/flip {sw:5.2f}")
    for other in ("memoryless", "average+hysteresis", "hmm"):
        d = np.array(out["double well"]["raw"]) - np.array(out[other]["raw"])
        out[f"diff double well-{other}"] = {"mean": round(float(d.mean()), 2), "se": round(float(d.std() / len(d) ** 0.5), 2)}
        print(f"5e double well - {other}: {out[f'diff double well-{other}']}")
    for k in GRIDS:
        out[k].pop("raw")
    return out


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not k.endswith("_per") and k != "raw"}
    return o


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="5a,5b,5c,5d,5e,5f,5g")
    ap.add_argument("--seeds", type=int, default=5)
    a = ap.parse_args()
    torch.set_num_threads(4)
    path = ROOT / "outputs" / "sim_ebm.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    for name in a.only.split(","):
        res[name] = strip({"5a": exp_5a, "5b": exp_5b, "5c": exp_5c, "5d": exp_5d, "5e": exp_5e, "5f": exp_5f, "5g": exp_5g, "5x": exp_5x}[name](a.seeds))
    path.write_text(json.dumps(res, indent=1))
    print("wrote", path)
