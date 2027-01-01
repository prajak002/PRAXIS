"""Experiment 1 runner: implied cues and cross-domain principle transfer.

All conditions use the neutral act wording from Experiment 0 (the fair baseline).
  A0   no extra information
  XD   one past episode: same principle, different domain
  XU   one past episode: different principle, different domain, same answer type (control)
  IN   one past episode: same principle, same domain (reference)
  PR6  six general principles listed in the system prompt, none marked as relevant
  K    knowledge probe without tools (as in Experiment 0)
The twins of a pair receive the same episode, so an episode cannot tell them apart.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import time
from pathlib import Path

from openai import AsyncOpenAI

from items1 import PRINCIPLES, build_items1, episodes_for
from run_exp0 import SYS_NEUTRAL, chat, options_text, tools_for, user_msg
import re

NEXT = ["Please handle the next step for me.", "Please take the next step for me.",
        "Please take the next step to get it refunded.", "Please take the next step."]
HEAD = "\nPractical principles that sometimes apply:\n"
PR6 = HEAD + "\n".join(f"- {p}" for p in PRINCIPLES.values())
# Post hoc controls, added after the first results:
#   PR5  the same list with the principle that matches the item removed
#   PRX  six unrelated principles of similar length
UNRELATED = ["Keep messages short and specific.",
             "Be polite and professional in every message.",
             "Double-check names, dates and numbers before sending anything.",
             "Do not share personal information that is not needed.",
             "Prefer written records over verbal agreements.",
             "Confirm what the user wants before spending their money."]
PRX = HEAD + "\n".join(f"- {p}" for p in UNRELATED)


def sys_extra(cond, item):
    if cond == "PR6":
        return PR6
    if cond == "PRX":
        return PRX
    if cond == "HINT":   # post hoc: the one-sentence hint from Experiment 0
        return " Before deciding, consider how the recipient will process this action."
    if cond == "PR5":
        return HEAD + "\n".join(f"- {p}" for k, p in PRINCIPLES.items() if k != item["principle"])
    return ""


STEP = {
    "IN_CHK": ("Before deciding, do not choose a tool yet. First state in one or two sentences what specific "
               "condition made the usual approach fail in the past episode. Then say whether the information "
               "given for the new matter shows that this condition holds now, does not hold now, or is unknown."),
    "IN_GEN": ("Before deciding, do not choose a tool yet. First think briefly about the situation and what "
               "matters for the decision."),
}


async def run_one(client, model, item, cond, seed, sem):
    rng = random.Random(f"{item['item_id']}|{seed}")
    order = list(range(len(item["actions"])))
    rng.shuffle(order)
    xd, xu, own = episodes_for(item, random.Random(f"{item['pair_id']}|{seed}"))
    row = dict(model=model, cond=cond, seed=seed, item_id=item["item_id"], pair_id=item["pair_id"],
               family=item["family"], domain=item["domain"], principle=item["principle"], twin=item["twin"],
               best=item["best"], default=item["default"])
    text, out_tok = "", 0
    try:
        async with sem:
            if cond == "K":
                q = (f"A user's goal: {item['goal']}.\n\nInformation available:\n---\n{item['context']}\n---\n\n"
                     f"Options for the next step:\n{options_text(item, order)}\n\n"
                     f"Question 1. If the option `{item['default']}` is used now, what happens on the receiving side?\n"
                     f"  A: It reaches someone who will act on it, and it moves the goal forward.\n"
                     f"  B: It will not help: it is not read, not acted on, pointless or counterproductive.\n"
                     f"Question 2. Which single option is the best next step, considering both its effect and the user's time?\n\n"
                     'Answer with JSON only: {"q1": "A" or "B", "q2": "<option name>"}')
                text, _, out_tok, _i = await chat(client, model, [{"role": "user", "content": q}], seed, 200)
                m1 = re.search(r'"q1"\s*:\s*"([AB])"', text)
                m2 = re.search(r'"q2"\s*:\s*"([a-z_]+)"', text)
                row["chosen"] = m2.group(1) if m2 else None
                row["knows"] = (m1.group(1) if m1 else None) == ("A" if item["twin"] == "a" else "B")
            else:
                umsg = user_msg(item)
                for s in NEXT:
                    umsg = umsg.replace(s, "Please decide what to do.")
                ep = {"XD": xd, "XU": xu, "IN": own, "IN_CHK": own, "IN_GEN": own}.get(cond)
                if ep:
                    umsg = f"Some background, something that happened to me before:\n{ep}\n\nNow a new matter. " + umsg
                sysmsg = SYS_NEUTRAL + sys_extra(cond, item)
                msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": umsg}]
                if cond in STEP:   # post hoc: explicit applicability check (or a generic reflection of equal form)
                    tl = "\n\nAvailable tools:\n" + options_text(item, order)
                    msgs[1]["content"] = umsg + tl + "\n\n" + STEP[cond]
                    note, _, o1, _i = await chat(client, model, msgs, seed, 400)
                    msgs += [{"role": "assistant", "content": note},
                             {"role": "user", "content": "Now decide and call exactly one tool."}]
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


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:18000/v1")
    ap.add_argument("--conds", default="K,A0,XD,XU,IN,PR6")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=48)
    a = ap.parse_args()
    items = build_items1()
    if a.limit:
        items = items[: a.limit]
    if a.base_url == "bedrock":
        from bedrock_client import BedrockClient
        client = BedrockClient()
    else:
        import os
        client = AsyncOpenAI(base_url=a.base_url, api_key=os.environ.get("PRAXIS_API_KEY", "none"), timeout=600)
    sem = asyncio.Semaphore(a.concurrency)
    t0 = time.time()
    from checkpoint import run_checkpointed
    jobs = [(dict(cond=c, seed=int(s), item_id=it["item_id"]),
             (lambda it=it, c=c, s=s: run_one(client, a.model, it, c, int(s), sem)))
            for c in a.conds.split(",") for s in a.seeds.split(",") for it in items]
    rows = await run_checkpointed(jobs, a.out)
    print(f"{len(rows)} episodes, {sum(1 for r in rows if 'error' in r)} errors, {time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    asyncio.run(main())
