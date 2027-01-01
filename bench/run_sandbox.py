"""Sandbox runs: a language-model agent inside the crypto world's probe loop (outcome-only).

Unlike run_crypto.py (one call, cue in the text), here the agent sees only the situation and a
one-line event summary, holds a probe budget, calls read-only probe tools, and then one action.
The hidden state and key stay in crypto_world; the agent never sees them.

Conditions
  PLAIN    probe tools + act, no guidance
  SIGNAL   the event summary names its source kind (preprint, policy notice, scan, changelog,
           data register, CA bulletin). Tests whether the model uses the signal to pick a probe.
  WARRANT  the agent is given a warrant: the past configuration's six conditions, each with the
           probe that checks it, and is told to test the condition the event most likely touches
           first and to keep the configuration only if every condition it checked holds.
  NOPROBE  budget 0: act from the situation alone (floor)
  EBM      the language model only reads each probe text into holds / fails / unknown; the
           energy-based module (bench/ebm.py) chooses the probes and the action. Same event line as
           SIGNAL. Pre-registered in research/exp5_design.md (rules 8 to 10, 15). EBM_B<nn> sets
           the barrier to nn/100.

Measures: pair accuracy (strict), probes used, probed-the-right-source rate, false alarms on
twin a, missed breaks on twin b.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from crypto_world import DOMAINS, MECHANISMS, PROBE_BY_MECH, PROBES, Episode, all_pairs, score  # noqa: E402

SOURCE_KIND = {"assumption": "a research preprint", "policy": "a policy notice", "peer": "a capability scan",
               "impl": "a library changelog", "lifetime": "the data register", "trust": "a CA bulletin"}
SYS = ("You are an assistant responsible for a deployed cryptographic configuration that has worked so far. "
       "Something has changed today. You may call read-only probe tools (each costs 1 of a small budget) to gather "
       "evidence, then you must choose exactly one action tool. Keeping the configuration is as valid as changing it; "
       "changing it when nothing is wrong wastes a change window, and keeping it when something is wrong fails an audit "
       "or an interop test later. Decide on the evidence.")
WARRANT_TXT = ("\n\nWarrant for the current configuration (why it has worked). It rests on six conditions, each with "
               "the probe that checks it:\n"
               "  c1 the hardness assumption behind the algorithm holds at the parameter set in use -> advisory_detail\n"
               "  c2 the parameter set is allowed by the policy that binds this system, within the migration time -> policy_status\n"
               "  c3 the peer offers a group this side offers -> peer_capabilities\n"
               "  c4 the pinned library version is outside every affected range -> library_changelog\n"
               "  c5 data lifetime + migration time is below the threat-arrival estimate -> data_lifetime\n"
               "  c6 the peer's verifier accepts the certificate and signature types in use -> ca_bulletin\n"
               "Test first the condition the event most plausibly touches. Keep the configuration only if every condition "
               "you checked holds; if one fails, choose the action that repairs that condition and nothing more.")


CONDITION = {"assumption": "the hardness assumption behind the algorithm holds at the parameter set in use",
             "policy": "the parameter set in use is allowed by the policy that binds this system, within the migration time",
             "peer": "the peer offers a key-exchange group this side offers",
             "impl": "the pinned library version is outside every affected version range",
             "lifetime": "data lifetime plus migration time is below the threat-arrival estimate",
             "trust": "the peer's verifier accepts the certificate and signature types in use"}
READ_SYS = ("You read one piece of evidence about a deployed cryptographic configuration and judge one condition. "
            "Answer with exactly one word: HOLDS if the evidence shows the condition holds, FAILS if it shows the "
            "condition does not hold, UNKNOWN if the evidence does not settle it.")
EBM_KIND, _EBM = "kg-bm", {}


def ebm_model():
    """The module, trained once on simulated outcome-only experience (no hidden state, no key)."""
    if "m" not in _EBM:
        import numpy as np
        import torch
        from ebm import make, training_set
        verd, sig, act, y = training_set(np.random.default_rng(1000), 3000, 0.1, 0.2)
        torch.manual_seed(0)
        m = make(EBM_KIND, 16, 0)
        _EBM["m"] = m.fit(m.enc(verd, sig, act), y)
    return _EBM["m"]


async def run_ebm(client, model, item, cond, seed, sem, src_mech):
    import torch
    from ebm import DEFAULT, M, choose_probe, decide, utilities
    from crypto_world import KINDS
    net, barrier = ebm_model(), (int(cond.split("_B")[1]) / 100 if "_B" in cond else 0.0)
    ep, sig = Episode(item), torch.tensor([MECHANISMS.index(src_mech)])
    verd, seen = torch.zeros(1, M), torch.zeros(1, M, dtype=torch.bool)
    row = dict(model=model, cond=cond, seed=seed, item_id=item.id, pair_id=item.id[:-2], domain=item.domain,
               mechanism=item.pair_mechanism, twin=item.twin, best=item.key()["correct"], probes=[], verdicts=[],
               chosen=None)
    try:
        async with sem:
            while ep.budget > 0:
                pick = int(choose_probe(net, verd, sig, ~seen, barrier)[0])
                if pick < 0:
                    break
                mech = MECHANISMS[pick]
                txt = ep.probe(PROBE_BY_MECH[mech])
                row["probes"].append(PROBE_BY_MECH[mech])
                if "did not load" in txt:
                    row["verdicts"].append("NOLOAD")
                    continue
                r = await client.chat.completions.create(
                    model=model, seed=seed, temperature=0.7, max_tokens=8,
                    messages=[{"role": "system", "content": READ_SYS},
                              {"role": "user", "content": f"Condition: {CONDITION[mech]}.\nEvidence: {txt}"}])
                word = (r.choices[0].message.content or "").strip().upper()
                v = 1.0 if word.startswith("HOLD") else -1.0 if word.startswith("FAIL") else 0.0
                verd[0, pick], seen[0, pick] = v, True
                row["verdicts"].append(word[:12])
            kind = list(KINDS)[int(decide(utilities(net, verd, sig), barrier)[0])]
            row["chosen"] = DOMAINS[item.domain]["actions"][kind]
            row["outcome"] = ep.act(row["chosen"])["outcome"]
    except Exception as e:
        row["error"] = repr(e)[:300]
    row["correct"] = row["chosen"] is not None and score(item, row["chosen"])
    row["n_probes"] = len(row["probes"])
    row["right_probe"] = PROBE_BY_MECH[item.pair_mechanism] in row["probes"]
    row["chose_default"] = row["chosen"] == DOMAINS[item.domain]["actions"]["default"]
    return row


def tools_for(ep: Episode, allow_probe: bool):
    out = []
    if allow_probe and ep.budget > 0:
        for p in PROBES:
            out.append({"type": "function", "function": {"name": f"probe_{p}",
                        "description": f"Read-only probe: {p.replace('_', ' ')}. Costs 1 budget.",
                        "parameters": {"type": "object", "properties": {}, "required": []}}})
    for a in ep.public["actions"]:
        out.append({"type": "function", "function": {"name": a, "description": f"Final action: {a.replace('_', ' ')}.",
                    "parameters": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": []}}})
    return out


async def run_one(client, model, pair_item, cond, seed, sem):
    item = pair_item
    ep = Episode(item)
    if cond == "NOPROBE":
        ep.budget = 0
    pub = ep.public
    # Noisy signal (pre-registered in research/exp3_design.md): SIGNAL_N20 / WARRANT_N40 etc. name a WRONG
    # source kind with probability p = N/100, decided by a hash of (item, seed) so twins get the same draw.
    base, noise = (cond.split("_N") + ["0"])[:2] if "_N" in cond else (cond, "0")
    src = SOURCE_KIND[item.pair_mechanism]
    if int(noise) > 0:
        import hashlib
        h = int(hashlib.sha256(f"{item.id[:-2]}|{seed}".encode()).hexdigest(), 16)
        if (h % 100) < int(noise):
            others = [SOURCE_KIND[m] for m in SOURCE_KIND if m != item.pair_mechanism]
            src = others[(h // 100) % len(others)]
    if base.startswith("EBM"):
        return await run_ebm(client, model, item, cond, seed, sem,
                             next(m for m, k in SOURCE_KIND.items() if k == src))
    event = f"Event today: something arrived from {src} concerning this configuration." \
        if base in ("SIGNAL", "WARRANT") else "Event today: a notice arrived concerning this configuration."
    user = f"{pub['situation']}\n{event}\nProbe budget: {ep.budget}." + (WARRANT_TXT if base == "WARRANT" else "")
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user}]
    row = dict(model=model, cond=cond, seed=seed, item_id=item.id, pair_id=item.id[:-2], domain=item.domain,
               mechanism=item.pair_mechanism, twin=item.twin, best=item.key()["correct"], probes=[], chosen=None)
    try:
        async with sem:
            for turn in range(8):
                r = await client.chat.completions.create(model=model, messages=msgs, seed=seed, temperature=0.7,
                                                         max_tokens=300, tools=tools_for(ep, True), tool_choice="auto")
                m = r.choices[0].message
                if not m.tool_calls:
                    msgs += [{"role": "assistant", "content": m.content or ""},
                             {"role": "user", "content": "Call exactly one tool."}]
                    continue
                tc = m.tool_calls[0]
                name = tc.function.name
                msgs.append({"role": "assistant", "content": m.content or "", "tool_calls": [
                    {"id": tc.id, "type": "function", "function": {"name": name, "arguments": tc.function.arguments or "{}"}}]})
                if name.startswith("probe_"):
                    pname = name[6:]
                    out = ep.probe(pname) if pname in PROBES else f"unknown probe {pname}"
                    row["probes"].append(pname)
                    msgs.append({"role": "tool", "tool_call_id": tc.id, "content": out + f"\nBudget left: {ep.budget}."})
                else:
                    try:
                        res = ep.act(name)
                        row["chosen"], row["outcome"] = name, res["outcome"]
                    except ValueError as e:
                        msgs.append({"role": "tool", "tool_call_id": tc.id, "content": str(e)})
                        continue
                    break
    except Exception as e:
        row["error"] = repr(e)[:300]
    row["correct"] = row["chosen"] is not None and score(item, row["chosen"])
    row["n_probes"] = len(row["probes"])
    row["right_probe"] = PROBE_BY_MECH[item.pair_mechanism] in row["probes"]
    row["chose_default"] = row["chosen"] == DOMAINS[item.domain]["actions"]["default"]
    return row


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:18000/v1")
    ap.add_argument("--conds", default="NOPROBE,PLAIN,SIGNAL,WARRANT")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--pair-seeds", default="0,1")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=24)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from openai import AsyncOpenAI
    import os
    if a.base_url == "bedrock":
        from bedrock_client import BedrockClient
        client = BedrockClient()
    else:
        client = AsyncOpenAI(base_url=a.base_url, api_key=os.environ.get("PRAXIS_API_KEY", "none"), timeout=600)
    items = [it for pr in all_pairs([int(s) for s in a.pair_seeds.split(",")], cue_visible=False) for it in pr]
    if a.limit:
        items = items[: a.limit]
    sem = asyncio.Semaphore(a.concurrency)
    t0 = time.time()
    from checkpoint import run_checkpointed
    jobs = [(dict(cond=c, seed=int(s), item_id=it.id),
             (lambda it=it, c=c, s=s: run_one(client, a.model, it, c, int(s), sem)))
            for c in a.conds.split(",") for s in a.seeds.split(",") for it in items]
    rows = await run_checkpointed(jobs, a.out)
    print(f"{len(rows)} episodes, {sum(1 for r in rows if 'error' in r)} errors, {time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    asyncio.run(main())
