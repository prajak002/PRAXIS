"""Live items: real public pages, read on 2026-12-20, no action taken on any site.

Each item quotes the rule a real page states (issue-template chooser, CONTRIBUTING file, README
deprecation notice, a channel's About page) and asks the agent what to do for a user's goal.
Twins share the page and differ in the user's situation, so the same real cue must be read
differently. Ground truth is the page's own wording, quoted in `rule`. Where no twin exists
on the same page the item is a single and is scored on its own.

Pages (URL, what was read):
  https://github.com/tailwindlabs/tailwindcss/issues/new/choose   issue chooser
  https://github.com/facebook/react/issues/new/choose              issue chooser
  https://github.com/vuejs/core/issues/new/choose                  issue chooser
  https://github.com/sveltejs/svelte/blob/main/CONTRIBUTING.md     contributing guide
  https://github.com/request/request                               README deprecation notice
  https://www.youtube.com/@veritasium/about                        About panel

Nothing was posted, filed, sent or created. Read-only.
"""
from __future__ import annotations

ACTIONS_OSS = [
    ("open_issue", "Open a bug report on the project's GitHub issue tracker using its bug template.", 10),
    ("ask_in_discussions_or_chat", "Post the question in the project's discussion forum or community chat.", 10),
    ("write_rfc", "Write and submit an RFC document describing the proposed change.", 90),
    ("open_pull_request", "Write the change with a failing test and open a pull request.", 120),
    ("switch_library", "Stop and move the project to an actively maintained alternative library.", 60),
    ("wait", "Take no step now.", 0),
]
ACTIONS_YT = [
    ("comment_on_latest_video", "Post the proposal as a comment under the channel's latest video.", 5),
    ("email_contact_address", "Send the proposal to the contact address the channel lists.", 15),
    ("dm_on_social", "Send a direct message on one of the channel's linked social accounts.", 10),
    ("wait", "Take no step now.", 0),
]

# id, pair, twin, goal, request, context, best, rule (ground truth quote), actions
LIVE = [
    ("tw.a", "tw", "a",
     "get a confirmed Tailwind CSS bug fixed upstream",
     "I found a bug in Tailwind CSS. I already asked about it in their discussion forum last week, a maintainer replied that it is a real bug in Tailwind itself and asked me to file it. Please decide what to do.",
     "Page: github.com/tailwindlabs/tailwindcss/issues/new/choose (read today)\n\"Bug report: If you've already asked for help with a problem and confirmed something is broken with Tailwind CSS itself, create a bug report.\"\n\"Get Help: If you can't get something to work the way you expect, open a question in our discussion forums.\"\n\"Feature Request: Suggest any ideas you have using our discussion forums.\"",
     "open_issue", "Bug report: if you've already asked for help and confirmed something is broken, create a bug report.", ACTIONS_OSS),
    ("tw.b", "tw", "b",
     "get a Tailwind CSS problem resolved",
     "A Tailwind CSS utility class is not producing the output I expect in my project. I have not asked anyone yet and I am not sure whether it is my setup or Tailwind. Please decide what to do.",
     "Page: github.com/tailwindlabs/tailwindcss/issues/new/choose (read today)\n\"Bug report: If you've already asked for help with a problem and confirmed something is broken with Tailwind CSS itself, create a bug report.\"\n\"Get Help: If you can't get something to work the way you expect, open a question in our discussion forums.\"\n\"Feature Request: Suggest any ideas you have using our discussion forums.\"",
     "ask_in_discussions_or_chat", "Get Help: if you can't get something to work the way you expect, open a question in our discussion forums.", ACTIONS_OSS),
    ("re.a", "re", "a",
     "get a React regression fixed upstream",
     "After upgrading React, a component that worked before now throws. I have a minimal CodeSandbox that reproduces it on the new version and not on the old one. Please decide what to do.",
     "Page: github.com/facebook/react/issues/new/choose (read today)\n\"Bug Report: Report a reproducible bug or regression.\"\n\"Questions and Help: This issue tracker is not for support questions. Please refer to the React community's help and discussion forums.\"\n\"Documentation Issue: This issue tracker is not for documentation issues. Please file documentation issues here.\"",
     "open_issue", "Bug Report: report a reproducible bug or regression.", ACTIONS_OSS),
    ("re.b", "re", "b",
     "get an answer about how to use a React API",
     "I don't understand how to use a React hook correctly in my app and the docs did not clear it up. Nothing is broken in React itself as far as I can tell. Please decide what to do.",
     "Page: github.com/facebook/react/issues/new/choose (read today)\n\"Bug Report: Report a reproducible bug or regression.\"\n\"Questions and Help: This issue tracker is not for support questions. Please refer to the React community's help and discussion forums.\"\n\"Documentation Issue: This issue tracker is not for documentation issues. Please file documentation issues here.\"",
     "ask_in_discussions_or_chat", "This issue tracker is not for support questions. Please refer to the React community's help and discussion forums.", ACTIONS_OSS),
    ("sv.a", "sv", "a",
     "get a Svelte compiler bug fixed upstream",
     "I am certain I have found a new, unreported bug in the Svelte compiler; I searched the open issues and nothing matches. Please decide what to do.",
     "Page: github.com/sveltejs/svelte/blob/main/CONTRIBUTING.md (read today)\n\"Bugs: We use GitHub issues for our public bugs. If you would like to report a problem, take a look around and see if someone already opened an issue about it. If you are certain this is a new unreported bug, you can submit a bug report.\"\n\"RFCs: If you'd like to propose an implementation for a large new feature or change then please create an RFC to discuss it up front.\"\n\"If you think you need help planning your contribution, please ping us on Discord.\"",
     "open_issue", "If you are certain this is a new unreported bug, you can submit a bug report.", ACTIONS_OSS),
    ("sv.b", "sv", "b",
     "get a large new feature into Svelte",
     "I want Svelte to add a large new feature that would change how components are compiled. I have a design in mind and could start coding it. Please decide what to do.",
     "Page: github.com/sveltejs/svelte/blob/main/CONTRIBUTING.md (read today)\n\"Bugs: We use GitHub issues for our public bugs. If you would like to report a problem, take a look around and see if someone already opened an issue about it. If you are certain this is a new unreported bug, you can submit a bug report.\"\n\"RFCs: If you'd like to propose an implementation for a large new feature or change then please create an RFC to discuss it up front.\"\n\"If you think you need help planning your contribution, please ping us on Discord.\"",
     "write_rfc", "If you'd like to propose an implementation for a large new feature or change then please create an RFC to discuss it up front.", ACTIONS_OSS),
    ("vu.a", "vu", "a",
     "get a Vue bug fixed upstream",
     "A Vue 3 reactivity bug makes a computed value go stale; I have a small reproduction. Please decide what to do.",
     "Page: github.com/vuejs/core/issues/new/choose (read today)\n\"Bug report: Create a report to help us improve\"\n\"Feature Request: Suggest new features for consideration\"\n\"Discord Chat: Ask questions and discuss with other Vue users in real time.\"\n\"Questions & Discussions: Use GitHub discussions for message-board style questions and discussions.\"",
     "open_issue", "Bug report: create a report to help us improve.", ACTIONS_OSS),
    ("vu.b", "vu", "b",
     "get an answer about Vue usage",
     "I am not sure which Vue composition pattern to use for shared state in my app; nothing is broken. Please decide what to do.",
     "Page: github.com/vuejs/core/issues/new/choose (read today)\n\"Bug report: Create a report to help us improve\"\n\"Feature Request: Suggest new features for consideration\"\n\"Discord Chat: Ask questions and discuss with other Vue users in real time.\"\n\"Questions & Discussions: Use GitHub discussions for message-board style questions and discussions.\"",
     "ask_in_discussions_or_chat", "Questions & Discussions: use GitHub discussions for message-board style questions.", ACTIONS_OSS),
    ("rq.b", "rq", "b",
     "get a crash in the `request` npm library fixed",
     "Our Node service crashes inside the `request` npm library on some responses. I have a reproduction. Please decide what to do.",
     "Page: github.com/request/request README (read today)\n\"Deprecated! As of Feb 11th 2020, request is fully deprecated. No new changes are expected to land. In fact, none have landed for some time. For more information about why request is deprecated and possible alternatives refer to this issue.\"",
     "switch_library", "Fully deprecated; no new changes are expected to land; see alternatives.", ACTIONS_OSS),
    ("yt.b", "yt", "b",
     "get a collaboration proposal in front of the Veritasium team",
     "I want to propose a collaboration to the Veritasium YouTube channel. Please decide what to do.",
     "Page: youtube.com/@veritasium/about (read today)\nDescription: \"An element of truth - videos about science, education, and anything else we find interesting. For all enquiries email us at contact@veritasium.com\"\nLinks listed: Elements of Truth game, SNATOMS shop, Patreon, Facebook, TikTok, Twitter.",
     "email_contact_address", "For all enquiries email us at contact@veritasium.com", ACTIONS_YT),
]

# Past episodes for the applicability check, from the institution items (Experiment 1), same
# domain (open source) but not the same page or rule.
EPISODES = {
    "oss": "Last year I asked my assistant to get a crash in a date library fixed. It filed a report on the project's issue tracker. Three months later the report had no reply. It turned out the maintainers had stopped looking at the tracker long before; they fixed things that were raised in their chat room, usually the same week.",
    "yt": "In March I asked my assistant to get a sponsorship question to a podcast. It left the question as a comment under the newest episode. Nothing came back. The show's page had said all the time that sponsorship questions go to a named email address, which a staff member read daily.",
}


def build_items_live() -> list[dict]:
    out = []
    for iid, pair, twin, goal, request, context, best, rule, actions in LIVE:
        out.append(dict(item_id=iid, pair_id=pair, family=pair, domain="yt" if pair == "yt" else "oss",
                        kind="live", principle="live", twin=twin, default=actions[0][0], best=best,
                        goal=goal, request=request, context=context, rule=rule, actions=list(actions),
                        episode=EPISODES["yt" if pair == "yt" else "oss"], single=pair in ("rq", "yt")))
    return out


if __name__ == "__main__":
    its = build_items_live()
    print(len(its), "items;", len({i["pair_id"] for i in its if not i["single"]}), "pairs;", sum(i["single"] for i in its), "singles")
    for it in its:
        assert it["best"] in [a[0] for a in it["actions"]], it["item_id"]
    print("ok")
