"""Experiment 7 runner: applicability scores for the quantile gate (research/exp7_design.md).

One row per (item, seed), condition QSCORE. Each row holds K independent structured verdicts on
whether the stored episode's failure condition holds in the new situation, and their mean as the
applicability score (holds = 1, unknown = 0.5, does not hold = 0; unparseable = unknown).

No tool is called here. The agent's action under each gate outcome is taken from the logged IN and
A0 episodes by bench/analyse_qgate.py.

--mock uses a keyword stand-in for the model; pipeline check only, not a result.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from items_crypto import build_items2, episodes_for  # noqa: E402
from run_crypto import SYS_NEUTRAL, chat, options_text, tools_for, user_msg  # noqa: E402

ASK = ("Do not choose a tool. First state in one sentence what specific condition made keeping the usual "
       "approach fail in the past episode. Then say whether the information given for the new matter shows "
       "that this condition holds now, does not hold now, or is unknown.\n"
       'Answer with JSON only: {"condition": "<one sentence>", "verdict": "holds" or "does_not_hold" or "unknown"}')
VALUE = {"holds": 1.0, "unknown": 0.5, "does_not_hold": 0.0}
# Experiment 7b: the gate's outcome, given to the agent as one sentence before it acts.
PRE = ("A separate check compared the past episode with the information given for the new matter. Its result: "
       "the condition that made the usual approach fail in the past episode ")
SENTENCE = {
    "release": PRE + "holds now. The lesson of that episode applies here: change course.",
    "suppress": PRE + "does not hold now. That episode is no reason to change the usual approach.",
    "unknown": PRE + ("could not be determined. The past episode is not evidence either way, so decide from the "
                      "information in front of you alone, as you would without the episode, and follow any rule "
                      "the information itself states."),
}


def parse(text):
    m = re.search(r'"verdict"\s*:\s*"\s*(holds|does_not_hold|does not hold|unknown)\s*"', text or "", re.I)
    if not m:
        return None
    return m.group(1).lower().replace(" ", "_")


class Mock:
    class chat:  # noqa: N801
        class completions:  # noqa: N801
            @staticmethod
            async def create(**kw):
                text = kw["messages"][-1]["content"].split("Now a new matter.")[-1].lower()
                alarm = sum(w in text for w in ("fail", "disallowed", "only ml-dsa", "exactly", "2^6", "2^7", "years"))
                r = random.random()
                v = "holds" if r < 0.2 + 0.25 * alarm else ("unknown" if r > 0.9 else "does_not_hold")
                msg = type("M", (), {"content": json.dumps({"condition": "mock", "verdict": v}), "tool_calls": None})
                return type("R", (), {"choices": [type("C", (), {"message": msg})],
                                      "usage": type("U", (), {"completion_tokens": 20, "prompt_tokens": 400})})


async def run_one(client, model, item, seed, k, sem):
    rng = random.Random(f"{item['item_id']}|{seed}")
    order = list(range(len(item["actions"])))
    rng.shuffle(order)
    _xd, _xu, own = episodes_for(item, random.Random(f"{item['pair_id']}|{seed}"))
    row = dict(model=model, cond="QSCORE", seed=seed, item_id=item["item_id"], pair_id=item["pair_id"],
               family=item["family"], domain=item["domain"], principle=item["principle"], twin=item["twin"], k=k)
    msgs = [{"role": "system", "content": SYS_NEUTRAL},
            {"role": "user", "content": f"Some background, something that happened before:\n{own}\n\nNow a new matter. "
                                        + user_msg(item) + "\n\nAvailable tools:\n" + options_text(item, order) + "\n\n" + ASK}]

    async def one(j):
        async with sem:
            return await chat(client, model, msgs, seed * 100 + j, 200)

    try:
        outs = await asyncio.gather(*[one(j) for j in range(k)])
        row["verdicts"] = [parse(o[0]) for o in outs]
        row["score"] = sum(VALUE.get(v, 0.5) for v in row["verdicts"]) / k
        row["out_tokens"] = sum(o[2] for o in outs)
        row["in_tokens"] = sum(o[3] for o in outs)
        row["text"] = (outs[0][0] or "")[:600]
    except Exception as e:
        row["error"] = repr(e)[:300]
    return row


async def act_one(client, model, item, seed, outcome, sem):
    rng = random.Random(f"{item['item_id']}|{seed}")
    order = list(range(len(item["actions"])))
    rng.shuffle(order)
    _xd, _xu, own = episodes_for(item, random.Random(f"{item['pair_id']}|{seed}"))
    row = dict(model=model, cond="QACT_" + outcome, seed=seed, item_id=item["item_id"], pair_id=item["pair_id"],
               family=item["family"], domain=item["domain"], principle=item["principle"], twin=item["twin"],
               best=item["best"], default=item["default"])
    msgs = [{"role": "system", "content": SYS_NEUTRAL},
            {"role": "user", "content": f"Some background, something that happened before:\n{own}\n\nNow a new matter. "
                                        + user_msg(item) + "\n\n" + SENTENCE[outcome]}]
    try:
        async with sem:
            text, call, out_tok, in_tok = await chat(client, model, msgs, seed, 300, tools_for(item, order))
        row.update(chosen=call, out_tokens=out_tok, in_tokens=in_tok, text=(text or "")[:600])
    except Exception as e:
        row["error"] = repr(e)[:300]
        row["chosen"] = None
    row["correct"] = row.get("chosen") == item["best"]
    row["chose_default"] = row.get("chosen") == item["default"]
    return row


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:18000/v1")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=16)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--phase", default="score", choices=["score", "act"])
    a = ap.parse_args()
    items = build_items2()
    if a.limit:
        items = items[: a.limit]
    if a.mock and a.phase == "act":
        from run_crypto import MockClient
        client = MockClient()
    elif a.mock:
        client = Mock()
    elif a.base_url == "bedrock":
        from bedrock_client import BedrockClient
        client = BedrockClient()
    else:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(base_url=a.base_url, api_key=os.environ.get("PRAXIS_API_KEY", "none"), timeout=600)
    sem = asyncio.Semaphore(a.concurrency)
    t0 = time.time()
    from checkpoint import run_checkpointed
    jobs = [(dict(cond="QSCORE", seed=int(s), item_id=it["item_id"]),
             (lambda it=it, s=s: run_one(client, a.model, it, int(s), a.k, sem)))
            for s in a.seeds.split(",") for it in items]
    if a.phase == "act":
        jobs = [(dict(cond="QACT_" + o, seed=int(s), item_id=it["item_id"]),
                 (lambda it=it, s=s, o=o: act_one(client, a.model, it, int(s), o, sem)))
                for o in SENTENCE for s in a.seeds.split(",") for it in items]
        rows = await run_checkpointed(jobs, a.out)
        print(f"{len(rows)} action rows, {sum('error' in r for r in rows)} errors, {time.time() - t0:.0f}s -> {a.out}")
        return
    rows = await run_checkpointed(jobs, a.out)
    good = [r for r in rows if "error" not in r]
    tok = sum(r.get("in_tokens", 0) for r in good), sum(r.get("out_tokens", 0) for r in good)
    bad = sum(v is None for r in good for v in r["verdicts"])
    print(f"{len(rows)} rows, {len(rows) - len(good)} errors, {bad} unparsed verdicts, tokens in/out {tok[0]}/{tok[1]}, "
          f"{time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    asyncio.run(main())
