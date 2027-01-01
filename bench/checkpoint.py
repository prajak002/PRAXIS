"""Run episodes with a checkpoint: each finished row is appended to the output file at once,
and a rerun with the same --out skips the rows already there (errored rows are run again)."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path


def _key(r):
    return (r.get("cond"), str(r.get("seed")), str(r.get("pair_seed", "")), r.get("item_id"))


async def run_checkpointed(jobs, out):
    """jobs: list of (key_row, coroutine_factory); key_row has cond, seed, item_id. Returns all rows."""
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "error" not in r:
                done[_key(r)] = r
    todo = [(k, f) for k, f in jobs if _key(k) not in done]
    if done:
        print(f"resuming: {len(done)} rows kept, {len(todo)} to run", flush=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in done.values():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()

        async def one(factory):
            r = await factory()
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            return r

        new = await asyncio.gather(*[one(fac) for _, fac in todo])
    return list(done.values()) + list(new)
