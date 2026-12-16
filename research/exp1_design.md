# Experiment 1 design (written before any model was run on these items)

Date: 2026-12-16.

Question: with implied cues, do plain agents fail, and does a lesson from one domain help in another?

Items: `bench/items1.py`. 6 principles x 3 domains = 18 families, 2 fillers, 36 minimal pairs, 72 items.
Cues are evidence (counts, activity, history), not statements that the default will fail.
One author, no expert validation: ground truth is the author's judgement.

Conditions (all with the neutral act wording), 5 seeds, temperature 0.7:
K (asked, no tools), A0 (plain), XD (one past episode, same principle, other domain),
XU (one past episode, other principle, other domain, same answer type: control),
IN (same principle, same domain), PR6 (six general principles in the system prompt).
Both twins of a pair get the same episode.

Primary measure: pair accuracy, bootstrap over families.

Rules fixed now:
1. Headroom gate. If A0 pair accuracy on the 32B model is above 85%, plain agents already
   handle these items and there is nothing to fix at this difficulty.
2. Transfer claim. Supported only if XD - XU >= 8 points with a 95% interval excluding 0
   on the 32B model. XD - A0 alone does not count (an episode may only make the agent cautious).
3. Principles claim. Supported only if PR6 - A0 >= 8 points with an interval excluding 0.
4. Over-caution check. Report twin-a accuracy; a gain on twin b paid for by a loss on twin a is not a gain.
