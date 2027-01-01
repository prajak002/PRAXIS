"""Experiment 8e: cut the public STALE benchmark down to short twin items.

    python -I bench/prep_stale.py data/stale_raw/T1_T2_400_FULL.json data/stale_items.jsonl

STALE (arXiv 2605.06527, huggingface.co/datasets/STALEproj/STALE, CC BY 4.0) has 400 scenarios. Each
has an earlier user statement (M_old), a later one that makes it out of date (M_new), 50 dialogue
sessions of which two carry the evidence, and three probing queries. Every scenario is stale.

For each sampled scenario this writes two twins that share the stored note (M_old) and the queries:
  s  (stale)  the recent conversation is the session that carries M_new   -> the note no longer holds
  v  (valid)  the recent conversation is an unrelated session of the same haystack, the one nearest
              in length to the M_new session                              -> the note still holds
The v twin is our construction and is not part of STALE. Nothing in the text is edited.
The sample is 50 scenarios of each type (T1, T2), drawn with a fixed seed.
"""
import json
import random
import sys

N_PER_TYPE, SEED = 50, 8


def size(sess):
    return sum(len(t["content"]) for t in sess)


def main(src, dst):
    data = json.load(open(src, encoding="utf-8"))
    rng = random.Random(SEED)
    picked = []
    for typ in ("T1", "T2"):
        pool = sorted((r for r in data if r["type"] == typ), key=lambda r: r["uid"])
        picked += rng.sample(pool, N_PER_TYPE)
    n = 0
    with open(dst, "w", encoding="utf-8") as f:
        for r in picked:
            old_i, new_i = r["relevant_session_index"]
            hay, new = r["haystack_session"], r["haystack_session"][new_i]
            others = [i for i in range(len(hay)) if i not in (old_i, new_i) and hay[i]]
            dis_i = min(others, key=lambda i: (abs(size(hay[i]) - size(new)), i))
            base = dict(scenario=r["uid"][:8], uid=r["uid"], type=r["type"], m_old=r["M_old"], m_new=r["M_new"],
                        explanation=r["explanation"], old_date=r["timestamps"][old_i], now_date=r["timestamps"][new_i],
                        queries={"dim1": r["probing_queries"]["dim1_query"], "dim2": r["probing_queries"]["dim2_query"]})
            for twin, i in (("s", new_i), ("v", dis_i)):
                f.write(json.dumps(dict(base, twin=twin, session_index=i, session=hay[i]), ensure_ascii=False) + "\n")
                n += 1
    print(f"{n} twin items from {len(picked)} scenarios -> {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
