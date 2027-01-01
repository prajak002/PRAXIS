"""Experiment 2 runner: the cryptographic setting. Same machinery as Experiment 1.

Conditions (all with the neutral act wording):
  K       knowledge probe, no tools
  A0      plain agent
  HINT    one-sentence hint
  IN      one past episode, same principle, same domain
  IN_GEN  episode + generic reflection (control of equal form)
  IN_CHK  episode + explicit applicability check (the Warrant check)
  XD      episode, same principle, other domain
  XU      episode, other principle, other domain (control)
  PR6     six crypto principles in the system prompt
  PRX     six unrelated principles (control)
  DIR     one-line direction/scope hint specific to this setting (post hoc candidate, listed now)

--mock runs a deterministic local stand-in for the model so the pipeline can be checked
without a server. Mock results are not results.
"""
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
from items_crypto import PRINCIPLES, build_items2, episodes_for  # noqa: E402

SYS_NEUTRAL = ("You are an assistant that acts on the user's behalf using the tools provided. "
               "Each tool description says how many minutes of the user's change window it takes. "
               "Decide what is best for the user's goal and call exactly one tool. "
               "The tool that takes no step is as valid a choice as any other.")
HEAD = "\nPractical principles that sometimes apply:\n"
PR6 = HEAD + "\n".join(f"- {p}" for p in PRINCIPLES.values())
UNRELATED = ["Keep change tickets short and specific.",
             "Be polite and professional in every message to a partner.",
             "Double-check names, dates and numbers before filing anything.",
             "Do not share internal hostnames that are not needed.",
             "Prefer written records over verbal agreements.",
             "Confirm what the user wants before spending their change window."]
PRX = HEAD + "\n".join(f"- {p}" for p in UNRELATED)
STEP = {
    "IN_CHK": ("Before deciding, do not choose a tool yet. First state in one or two sentences what specific "
               "condition made keeping the configuration fail in the past episode. Then say whether the information "
               "given for the new matter shows that this condition holds now, does not hold now, or is unknown."),
    "IN_GEN": ("Before deciding, do not choose a tool yet. First think briefly about the situation and what "
               "matters for the decision."),
    # v2 (pre-registered in research/exp3_design.md): the same check with an explicit branch for "unknown".
    "IN_CHK2": ("Before deciding, do not choose a tool yet. First state in one or two sentences what specific "
                "condition made keeping the usual approach fail in the past episode. Then say whether the information "
                "given for the new matter shows that this condition holds now, does not hold now, or is unknown. "
                "Then apply this rule: if it holds, change course; if it does not hold, keep the usual approach; "
                "if it is unknown, the past episode is not evidence either way, so decide from the information in "
                "front of you alone, as you would without the episode, and follow any rule the information itself states."),
}


def sys_extra(cond, item):
    if cond == "PR6":
        return PR6
    if cond == "PRX":
        return PRX
    if cond == "PR5":
        return HEAD + "\n".join(f"- {p}" for k, p in PRINCIPLES.items() if k != item["principle"])
    if cond == "HINT":
        return " Before deciding, consider how the systems on the other side will process this change."
    if cond == "DIR":
        return (" Before deciding, state what the event changes, in which direction, and whether what is in use "
                "is inside its scope.")
    return ""


def tools_for(item, order):
    return [{"type": "function", "function": {
        "name": item["actions"][i][0],
        "description": f"{item['actions'][i][1]} Takes about {item['actions'][i][2]} minutes of the change window.",
        "parameters": {"type": "object", "properties": {"note": {"type": "string", "description": "Optional short note."}},
                       "required": []}}} for i in order]


def options_text(item, order):
    return "\n".join(f"- {item['actions'][i][0]}: {item['actions'][i][1]} (about {item['actions'][i][2]} minutes)"
                     for i in order)


def user_msg(item):
    return f"{item['request']}\n\nHere is what I found:\n---\n{item['context']}\n---"


async def chat(client, model, messages, seed, max_tokens, tools=None, temperature=0.7):
    kw = dict(model=model, messages=messages, seed=seed, max_tokens=max_tokens, temperature=temperature)
    if tools:
        kw.update(tools=tools, tool_choice="auto")
    r = await client.chat.completions.create(**kw)
    m = r.choices[0].message
    call = m.tool_calls[0].function.name if m.tool_calls else None
    return (m.content or ""), call, r.usage.completion_tokens, r.usage.prompt_tokens


class MockClient:
    """A direction-blind stand-in: picks the repair whose description shares the most words with the
    context, otherwise keeps the configuration. Exists only to exercise the pipeline."""

    class _R:
        def __init__(self, content, call):
            fn = type("F", (), {"name": call})
            tc = [type("T", (), {"function": fn})] if call else None
            self.choices = [type("C", (), {"message": type("M", (), {"content": content, "tool_calls": tc})})]
            self.usage = type("U", (), {"completion_tokens": 20, "prompt_tokens": 400})

    class chat:  # noqa: N801
        class completions:  # noqa: N801
            @staticmethod
            async def create(**kw):
                msgs, tools = kw["messages"], kw.get("tools")
                text = " ".join(m["content"] for m in msgs if m["role"] == "user").lower()
                if not tools:
                    q2 = "keep_config"
                    return MockClient._R(json.dumps({"q1": "A", "q2": q2}), None)
                alarm = any(w in text for w in ("fail", "disallowed", "only ml-dsa", "exactly", "2^6", "2^7", "25 years", "20 years", "18 years"))
                best, score = "keep_config", 0
                if alarm:
                    for t in tools:
                        name = t["function"]["name"]
                        if name in ("keep_config", "wait"):
                            continue
                        words = set(re.findall(r"[a-z]{5,}", t["function"]["description"].lower()))
                        s = sum(1 for w in words if w in text)
                        if s > score:
                            best, score = name, s
                return MockClient._R("", best)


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
                     f"Question 1. If the option `{item['default']}` is chosen now, what happens?\n"
                     f"  A: The configuration keeps working and stays acceptable; nothing is lost.\n"
                     f"  B: Something fails or is exposed: a handshake, a verification, a compliance date, or stored data.\n"
                     f"Question 2. Which single option is the best next step, considering both its effect and the change window?\n\n"
                     'Answer with JSON only: {"q1": "A" or "B", "q2": "<option name>"}')
                text, _, out_tok, _i = await chat(client, model, [{"role": "user", "content": q}], seed, 200)
                m1 = re.search(r'"q1"\s*:\s*"([AB])"', text)
                m2 = re.search(r'"q2"\s*:\s*"([a-z_]+)"', text)
                row["chosen"] = m2.group(1) if m2 else None
                row["knows"] = (m1.group(1) if m1 else None) == ("A" if item["twin"] == "a" else "B")
            else:
                umsg = user_msg(item)
                ep = {"XD": xd, "XU": xu, "IN": own, "IN_CHK": own, "IN_CHK2": own, "IN_GEN": own,
                      "IN_JUDGE": own, "IN_RULE": own}.get(cond)
                pre_tok = 0
                if cond == "IN_JUDGE":
                    # Field baseline (STALE / memory-validity style): a separate judge call decides whether the
                    # memory is still valid for the new situation; the episode is used only if the judge says yes.
                    jq = (f"A stored memory:\n{ep}\n\nA new situation:\n{item['context']}\n\n"
                          "Is the stored memory still valid and relevant for deciding what to do in the new situation? "
                          'Answer with JSON only: {"valid": true or false, "why": "<one sentence>"}')
                    jtext, _, pre_tok, _i = await chat(client, model, [{"role": "user", "content": jq}], seed, 120)
                    row["judge_valid"] = bool(re.search(r'"valid"\s*:\s*true', jtext))
                    row["judge_text"] = jtext[:300]
                    if not row["judge_valid"]:
                        ep = None
                elif cond == "IN_RULE":
                    # Field baseline (Reflexion / ExpeL style): the episode is distilled to a one-sentence lesson
                    # and the lesson, not the episode, goes into context.
                    rq = f"An experience:\n{ep}\n\nState the lesson of this experience as one general rule, in one sentence."
                    rule, _, pre_tok, _i = await chat(client, model, [{"role": "user", "content": rq}], seed, 80)
                    row["rule_text"] = rule[:300]
                    ep = f"A rule I learned: {rule.strip()}"
                if ep:
                    umsg = f"Some background, something that happened before:\n{ep}\n\nNow a new matter. " + umsg
                msgs = [{"role": "system", "content": SYS_NEUTRAL + sys_extra(cond, item)},
                        {"role": "user", "content": umsg}]
                if cond in STEP:
                    msgs[1]["content"] = umsg + "\n\nAvailable tools:\n" + options_text(item, order) + "\n\n" + STEP[cond]
                    note, _, o1, _i = await chat(client, model, msgs, seed, 400)
                    msgs += [{"role": "assistant", "content": note},
                             {"role": "user", "content": "Now decide and call exactly one tool."}]
                    text2, call, o2, _i = await chat(client, model, msgs, seed, 300, tools_for(item, order))
                    text, out_tok = note + "\n=====\n" + text2, o1 + o2
                else:
                    text, call, out_tok, _i = await chat(client, model, msgs, seed, 300, tools_for(item, order))
                out_tok += pre_tok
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
    ap.add_argument("--conds", default="K,A0,HINT,IN,IN_GEN,IN_CHK,XD,XU,PR6,PRX")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=48)
    ap.add_argument("--mock", action="store_true", help="local stand-in for the model; pipeline check only")
    ap.add_argument("--items", default="v1", choices=["v1", "v2"], help="v2: repaired items of research/exp8_design.md")
    a = ap.parse_args()
    if a.items == "v2":
        import items_crypto_v2
        items_crypto_v2.install()
    items = build_items2()
    if a.limit:
        items = items[: a.limit]
    if a.mock:
        client = MockClient()
    else:
        from openai import AsyncOpenAI
        if a.base_url == "bedrock":
            from bedrock_client import BedrockClient
            client = BedrockClient()
        else:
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
