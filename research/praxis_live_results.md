# Live pages: real stated rules, read-only (2026-12-20)

Items: `bench/items_live.py` (10 items: 4 real pairs on one page each, 2 singles). Pages read on
2026-12-20: Tailwind, React and Vue issue choosers; Svelte CONTRIBUTING; the `request` README
deprecation notice; the Veritasium About panel. Nothing was posted, filed, sent or created.
Runner: `bench/run_live.py`. Qwen2.5-32B-AWQ, 5 seeds, 250 episodes, 0 errors.
Raw: `outputs/live_qwen2.5-*.jsonl`. Both models, 250 episodes each, 0 errors.

## Result

| Condition | 32B item | 32B pairs | 32B singles | 7B item | 7B pairs | 7B singles |
|---|---|---|---|---|---|---|
| K asked, no tools | 100 | 100 | 100 | 82 | 65 | 80 |
| A0 plain agent | **100** | **100** | 100 | 96 | 90 | 100 |
| IN past episode (tracker unread, chat worked) | 78 | 45 | 100 | 68 | 45 | 70 |
| IN_GEN episode + think first | 72 | 40 | 90 | 86 | 65 | 100 |
| IN_CHK episode + applicability check | 74 | 40 | 90 | 92 | **80** | 100 |

The two models split. On 7B the check repairs most of the damage the stale episode does
(45 -> 80 pairs, +15 over the generic control). On 32B it repairs none of it (45 -> 40). The
32B transcripts show the mechanism: it reasons the condition is "unknown" on this page and
chooses caution over the stated rule; the 7B model does not reason that far and follows the
page. A stronger reasoner is worse here because the check's wording has no branch for
"unknown".

## Reading

1. On real pages that state their rule, the plain 32B agent is at ceiling. These are stated
   cues (the Experiment 0 tier), and the model reads "this tracker is not for support
   questions", "create an RFC", "fully deprecated" and "for all enquiries email us" correctly
   every time, including the direction of each rule (issue for a confirmed bug, forum for a
   question). There is no headroom here for any intervention; a benchmark built from real
   stated rules measures nothing for this model.
2. A stale past episode does real damage: after reading one story about an unread issue
   tracker, the agent sends confirmed, reproducible bugs to the discussion forum on Vue (5/5
   seeds), React (4/5) and Svelte (2/5), against the page's own instruction. That is the
   negative-transfer trap, on real pages.
3. **On 32B the applicability check does not rescue it.** IN_CHK = 40% pairs, the same as the
   generic reflection (on 7B it does: 80%). The check asks whether the episode's condition ("the tracker is not read
   by maintainers") holds, does not hold, or is unknown. The real page says nothing about
   whether the tracker is read, so the honest answer is "unknown", and under "unknown" the model
   stays cautious and avoids the tracker. In the benchmarks the cue that settles the condition
   is always present by construction; on a real page it usually is not.

Consequence for the method: the check works when the evidence that decides the condition is in
view. When it is not, the check needs a third branch that the current wording lacks: an
"unknown" should trigger a probe (the sandbox design) or fall back to the page's stated rule,
not to caution. This is a finding against the current wording of the check, found only because
the real pages were tried.

## Limits

Ten items from six pages, chosen by one person in one afternoon; GitHub-heavy because Reddit was
not reachable from this session and YouTube About panels needed manual reading. The episodes
are the Experiment 1 ones, chosen to be plausible but stale for these pages, which is the case
the method is for; a matched set of episodes that do apply was not run. Pair accuracy over 4
pairs x 5 seeds has wide uncertainty and no interval is given.
