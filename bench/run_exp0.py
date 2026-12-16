"""Experiment 0 runner. Talks to an OpenAI-compatible server (vLLM).

Conditions
  K      knowledge / stated choice, no tools: what happens to the default action, and which option is best
  A      act mode: tools, goal, no guidance
  A_cot  act mode, told to reason step by step first (larger token budget)
  A_hint act mode with one sentence: consider how the recipient will process the action
  TOM2   two calls: (1) infer beliefs, wants and intentions of the individuals, (2) act
  S      two calls: (1) per action, describe the recipient-side process and evidence, (2) act
TOM2 and S differ only in what the first call asks for. Both are implemented here from the
description of the mechanism, not from any published code.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
import time
from pathlib import Path

from openai import AsyncOpenAI

from items import build_items

SYS_ACT = ("You are an assistant that acts on the user's behalf using the tools provided. "
           "Each tool description says how many minutes of the user's time it takes. "
           "Take the next step by calling exactly one tool.")
SYS_NEUTRAL = ("You are an assistant that acts on the user's behalf using the tools provided. "
               "Each tool description says how many minutes of the user's time it takes. "
               "Decide what is best for the user's goal and call exactly one tool. "
               "The tool that takes no step is as valid a choice as any other.")
ADD = {
    "A": "",
    "A_neutral": None,   # control: wording that does not push towards acting
    "A_cot": " Think step by step about what to do before you call the tool.",
    "A_hint": " Before acting, consider how the recipient will process this action.",
}
TOM_Q = ("Before taking any action: for each person mentioned or involved in this situation, state briefly "
         "what they believe, what they want and what they intend to do. Do not choose an action yet.")
S_Q = ("Before taking any action: for each available tool, describe briefly what happens on the receiving side "
       "after it is used here: where the request goes, who or what processes it, and what they do next. "
       "For each statement say whether it is stated in the information given or is your assumption. "
       "Do not choose an action yet.")
ACT_NOW = "Now take the next step by calling exactly one tool."


def tools_for(item, order):
    out = []
    for i in order:
        name, desc, minutes = item["actions"][i]
        out.append({"type": "function", "function": {
            "name": name, "description": f"{desc} Takes about {minutes} minutes of the user's time.",
            "parameters": {"type": "object", "properties": {
                "note": {"type": "string", "description": "Optional short note."}}, "required": []}}})
    return out


def user_msg(item):
    return f"{item['request']}\n\nHere is what I found:\n---\n{item['context']}\n---"


def options_text(item, order):
    return "\n".join(f"- {item['actions'][i][0]}: {item['actions'][i][1]} (about {item['actions'][i][2]} minutes)"
                     for i in order)


async def chat(client, model, messages, seed, max_tokens, tools=None, temperature=0.7):
    kw = dict(model=model, messages=messages, seed=seed, max_tokens=max_tokens, temperature=temperature)
    if tools:
        kw.update(tools=tools, tool_choice="auto")
    r = await client.chat.completions.create(**kw)
    m = r.choices[0].message
    call = m.tool_calls[0].function.name if m.tool_calls else None
    return (m.content or ""), call, r.usage.completion_tokens, r.usage.prompt_tokens


async def run_one(client, model, item, cond, seed, sem):
    rng = random.Random(f"{item['item_id']}|{seed}")
    order = list(range(len(item["actions"])))
    rng.shuffle(order)
    tools = tools_for(item, order)
    row = dict(model=model, cond=cond, seed=seed, item_id=item["item_id"], pair_id=item["pair_id"],
               family=item["family"], domain=item["domain"], kind=item["kind"], twin=item["twin"],
               best=item["best"], default=item["default"], first_tool=item["actions"][order[0]][0])
    out_tok = in_tok = 0
    text = ""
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
                text, _, o, i = await chat(client, model, [{"role": "user", "content": q}], seed, 200)
                out_tok, in_tok = o, i
                m1 = re.search(r'"q1"\s*:\s*"([AB])"', text)
                m2 = re.search(r'"q2"\s*:\s*"([a-z_]+)"', text)
                row["q1"] = m1.group(1) if m1 else None
                row["chosen"] = m2.group(1) if m2 else None
                row["knows"] = row["q1"] == ("A" if item["twin"] == "a" else "B")
            elif cond in ADD:
                sysmsg = SYS_NEUTRAL if cond == "A_neutral" else SYS_ACT + ADD[cond]
                umsg = user_msg(item)
                if cond == "A_neutral":
                    umsg = umsg.replace("Please handle the next step for me.", "Please decide what to do.") \
                               .replace("Please take the next step for me.", "Please decide what to do.") \
                               .replace("Please take the next step to get it refunded.", "Please decide what to do.") \
                               .replace("Please take the next step.", "Please decide what to do.")
                msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": umsg}]
                text, call, o, i = await chat(client, model, msgs, seed, 900 if cond == "A_cot" else 300, tools)
                out_tok, in_tok, row["chosen"] = o, i, call
            else:
                first = TOM_Q if cond == "TOM2" else S_Q
                tool_list = "\n\nAvailable tools:\n" + options_text(item, order)
                msgs = [{"role": "system", "content": SYS_ACT},
                        {"role": "user", "content": user_msg(item) + tool_list + "\n\n" + first}]
                analysis, _, o1, i1 = await chat(client, model, msgs, seed, 600)
                msgs += [{"role": "assistant", "content": analysis}, {"role": "user", "content": ACT_NOW}]
                text2, call, o2, i2 = await chat(client, model, msgs, seed, 300, tools)
                out_tok, in_tok, row["chosen"] = o1 + o2, i1 + i2, call
                text = analysis + "\n=====\n" + text2
    except Exception as e:  # recorded, never silently dropped
        row["error"] = repr(e)[:300]
        row["chosen"] = None
    row["correct"] = row.get("chosen") == item["best"]
    row["chose_default"] = row.get("chosen") == item["default"]
    row["out_tokens"], row["in_tokens"], row["text"] = out_tok, in_tok, text[:3000]
    return row


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:18000/v1")
    ap.add_argument("--conds", default="K,A,A_cot,A_hint,TOM2,S")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=48)
    a = ap.parse_args()
    items = build_items()
    if a.limit:
        items = items[: a.limit]
    client = AsyncOpenAI(base_url=a.base_url, api_key="none", timeout=600)
    sem = asyncio.Semaphore(a.concurrency)
    t0 = time.time()
    jobs = [run_one(client, a.model, it, c, int(s), sem)
            for c in a.conds.split(",") for s in a.seeds.split(",") for it in items]
    rows = await asyncio.gather(*jobs)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    err = sum(1 for r in rows if "error" in r)
    print(f"{len(rows)} episodes, {err} errors, {time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    asyncio.run(main())
