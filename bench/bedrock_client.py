"""Amazon Bedrock Converse behind the small part of the OpenAI client the runners use.

    client = BedrockClient()                      # reads AWS_BEARER_TOKEN_BEDROCK
    r = await client.chat.completions.create(model=..., messages=..., tools=..., max_tokens=...)
    r.choices[0].message.content / .tool_calls[0].function.name / r.usage.completion_tokens

Selected in the runners with --base-url bedrock (region from PRAXIS_BEDROCK_REGION, default us-east-1).
Converse has no seed parameter: the seed still fixes the item and tool order in the runner, and
the sampling at temperature 0.7 is not reproducible call by call.

Models that reason before answering spend output tokens on it, and the runners' limits (300 for
an action turn) were set for models that do not. PRAXIS_MIN_TOKENS raises every limit to at least
that value; it is recorded in the results note when used.
"""
from __future__ import annotations

import asyncio
import json
import os
import random
from urllib.parse import quote

import httpx

RETRY = {429, 500, 502, 503, 504, 529}


class _Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def _to_converse(messages):
    system, out = [], []

    def push(role, blocks):
        blocks = [b for b in blocks if not ("text" in b and not b["text"].strip())]
        if not blocks:
            return
        if out and out[-1]["role"] == role:
            out[-1]["content"] += blocks
        else:
            out.append({"role": role, "content": blocks})

    for m in messages:
        role, content = m["role"], m.get("content") or ""
        if role == "system":
            system.append({"text": content})
        elif role == "user":
            push("user", [{"text": content}])
        elif role == "assistant":
            blocks = [{"text": content}]
            for tc in m.get("tool_calls") or []:
                args = tc["function"].get("arguments") or "{}"
                try:
                    args = json.loads(args)
                except ValueError:
                    args = {}
                blocks.append({"toolUse": {"toolUseId": tc["id"], "name": tc["function"]["name"], "input": args}})
            push("assistant", blocks)
        elif role == "tool":
            push("user", [{"toolResult": {"toolUseId": m["tool_call_id"], "content": [{"text": content or "(empty)"}]}}])
    return system, out


class _Completions:
    def __init__(self, owner):
        self.o = owner

    async def create(self, model, messages, max_tokens=300, temperature=0.7, tools=None, tool_choice=None, seed=None, **_):
        system, msgs = _to_converse(messages)
        body = {"messages": msgs,
                "inferenceConfig": {"maxTokens": max(int(max_tokens), self.o.min_tokens), "temperature": temperature}}
        if system:
            body["system"] = system
        if tools:
            body["toolConfig"] = {"tools": [{"toolSpec": {
                "name": t["function"]["name"], "description": t["function"].get("description") or t["function"]["name"],
                "inputSchema": {"json": t["function"].get("parameters") or {"type": "object", "properties": {}}}}} for t in tools]}
        if model in self.o.no_temperature:
            del body["inferenceConfig"]["temperature"]
        url = f"{self.o.base}/model/{quote(model, safe='')}/converse"
        last = None
        for attempt in range(self.o.retries):
            try:
                r = await self.o.http.post(url, json=body)
            except httpx.HTTPError as e:
                last = repr(e)
            else:
                if r.status_code == 200:
                    return self._wrap(r.json())
                last = f"{r.status_code} {r.text[:300]}"
                if r.status_code == 400 and "temperature" in r.text and "temperature" in body["inferenceConfig"]:
                    # some models fix their own sampling; the runner then uses the model default
                    del body["inferenceConfig"]["temperature"]
                    self.o.no_temperature.add(model)
                    continue
                if r.status_code not in RETRY:
                    break
            # throttling (429) is the usual cause: back off up to a minute and keep trying
            await asyncio.sleep(min(60, 2 ** min(attempt, 6)) * (0.5 + random.random()))
        raise RuntimeError(f"bedrock converse failed: {last}")

    @staticmethod
    def _wrap(j):
        text, calls = [], []
        for b in j["output"]["message"]["content"]:
            if "text" in b:
                text.append(b["text"])
            elif "toolUse" in b:
                tu = b["toolUse"]
                calls.append(_Obj(id=tu["toolUseId"], type="function",
                                  function=_Obj(name=tu["name"], arguments=json.dumps(tu.get("input") or {}))))
        u = j.get("usage", {})
        msg = _Obj(content="".join(text), tool_calls=calls or None)
        return _Obj(choices=[_Obj(message=msg, finish_reason=j.get("stopReason"))],
                    usage=_Obj(completion_tokens=u.get("outputTokens", 0), prompt_tokens=u.get("inputTokens", 0)))


class BedrockClient:
    def __init__(self, region=None, timeout=600):
        key = os.environ.get("AWS_BEARER_TOKEN_BEDROCK")
        if not key:
            raise SystemExit("AWS_BEARER_TOKEN_BEDROCK is not set")
        region = region or os.environ.get("PRAXIS_BEDROCK_REGION", "us-east-1")
        self.base = f"https://bedrock-runtime.{region}.amazonaws.com"
        self.min_tokens = int(os.environ.get("PRAXIS_MIN_TOKENS", "0"))
        self.no_temperature = set()
        self.retries = int(os.environ.get("PRAXIS_RETRIES", "30"))
        self.http = httpx.AsyncClient(timeout=timeout, headers={"Authorization": f"Bearer {key}"})
        self.chat = _Obj(completions=_Completions(self))
