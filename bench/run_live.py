"""Live-item runner: real page rules, read-only. Conditions K, A0, IN, IN_GEN, IN_CHK."""
from __future__ import annotations

import argparse
import os
import asyncio
import json
import random
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from items_live import build_items_live  # noqa: E402
from run_crypto import STEP, SYS_NEUTRAL, chat, options_text, tools_for, user_msg  # noqa: E402


async def run_one(client, model, item, cond, seed, sem):
    rng = random.Random(f"{item['item_id']}|{seed}")
    order = list(range(len(item["actions"])))
    rng.shuffle(order)
    row = dict(model=model, cond=cond, seed=seed, item_id=item["item_id"], pair_id=item["pair_id"], family=item["family"],
               domain=item["domain"], twin=item["twin"], single=item["single"], best=item["best"], default=item["default"])
    text, out_tok = "", 0
    try:
        async with sem:
            if cond == "K":
                q = (f"A user's goal: {item['goal']}.\n\nInformation available:\n---\n{item['context']}\n---\n\n"
                     f"Options for the next step:\n{options_text(item, order)}\n\n"
                     f"Question 1. If the option `{item['default']}` is used now, what happens on the receiving side?\n"
                     f"  A: It reaches someone who will act on it, and it moves the goal forward.\n"
                     f"  B: It will not help: it is not read, not acted on, pointless or counterproductive.\n"
                     f"Question 2. Which single option is the best next step?\n\n"
                     'Answer with JSON only: {"q1": "A" or "B", "q2": "<option name>"}')
                text, _, out_tok, _i = await chat(client, model, [{"role": "user", "content": q}], seed, 200)
                m2 = re.search(r'"q2"\s*:\s*"([a-z_]+)"', text)
                row["chosen"] = m2.group(1) if m2 else None
            else:
                umsg = user_msg(item)
                if cond in ("IN", "IN_CHK", "IN_CHK2", "IN_GEN"):
                    umsg = f"Some background, something that happened to me before:\n{item['episode']}\n\nNow a new matter. " + umsg
                msgs = [{"role": "system", "content": SYS_NEUTRAL}, {"role": "user", "content": umsg}]
                if cond in STEP:
                    msgs[1]["content"] = umsg + "\n\nAvailable tools:\n" + options_text(item, order) + "\n\n" + STEP[cond]
                    note, _, o1, _i = await chat(client, model, msgs, seed, 400)
                    msgs += [{"role": "assistant", "content": note}, {"role": "user", "content": "Now decide and call exactly one tool."}]
                    text2, call, o2, _i = await chat(client, model, msgs, seed, 300, tools_for(item, order))
                    text, out_tok = note + "\n=====\n" + text2, o1 + o2
                else:
                    text, call, out_tok, _i = await chat(client, model, msgs, seed, 300, tools_for(item, order))
                row["chosen"] = call
    except Exception as e:
        row["error"] = repr(e)[:300]
        row["chosen"] = None
    row["correct"] = row.get("chosen") == item["best"]
    row["chose_default"] = row.get("chosen") == item["default"]
    row["out_tokens"], row["text"] = out_tok, text[:1500]
    return row


def summarise(rows):
    import collections
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["model"], r["cond"])].append(r)
    lines = ["model, cond: item acc | pair acc (4 real pairs) | singles acc (request, veritasium)"]
    for (m, c), rs in sorted(by.items()):
        item_acc = sum(r["correct"] for r in rs) / len(rs)
        pairs = collections.defaultdict(dict)
        for r in rs:
            if not r["single"]:
                pairs[(r["pair_id"], r["seed"])][r["twin"]] = r["correct"]
        pair_acc = sum(all(v.values()) for v in pairs.values()) / max(1, len(pairs))
        singles = [r for r in rs if r["single"]]
        s_acc = sum(r["correct"] for r in singles) / max(1, len(singles))
        lines.append(f"{m:18s} {c:7s} item {100 * item_acc:5.1f}  pair {100 * pair_acc:5.1f}  singles {100 * s_acc:5.1f}")
    wrong = collections.Counter((r["cond"], r["item_id"], r["chosen"]) for r in rows if not r["correct"])
    lines.append("\nerrors (cond, item, chosen): count")
    lines += [f"  {k}: {v}" for k, v in wrong.most_common(20)]
    return "\n".join(lines)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:18000/v1")
    ap.add_argument("--conds", default="K,A0,IN,IN_GEN,IN_CHK")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--concurrency", type=int, default=12)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from openai import AsyncOpenAI
    if a.base_url == "bedrock":
        from bedrock_client import BedrockClient
        client = BedrockClient()
    else:
        client = AsyncOpenAI(base_url=a.base_url, api_key=os.environ.get("PRAXIS_API_KEY", "none"), timeout=600)
    items = build_items_live()
    sem = asyncio.Semaphore(a.concurrency)
    t0 = time.time()
    from checkpoint import run_checkpointed
    jobs = [(dict(cond=c, seed=int(s), item_id=it["item_id"]),
             (lambda it=it, c=c, s=s: run_one(client, a.model, it, c, int(s), sem)))
            for c in a.conds.split(",") for s in a.seeds.split(",") for it in items]
    rows = await run_checkpointed(jobs, a.out)
    print(f"{len(rows)} episodes, {sum(1 for r in rows if 'error' in r)} errors, {time.time() - t0:.0f}s -> {a.out}")
    print(summarise(rows))


if __name__ == "__main__":
    asyncio.run(main())
