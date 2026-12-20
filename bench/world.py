"""Institution world: a simulator with hidden conditions for the Warrant benchmark.

An agent acts on an institution from outside (an employer, an open-source project, a
support desk, a sales prospect, a research lab). Whether an action works depends on hidden
conditions of that institution, one per mechanism type:

    unread     the channel the action uses is read by someone
    dead       the opportunity still exists
    capacity   the queue behind the channel is short enough to be reached in time
    addressee  the usual contact is the person who decides
    timing     the institution can act now (no freeze, sabbatical or budget lock)
    prereq     whatever the institution requires first has been provided

The agent never sees these conditions. It sees a situation, can spend a budget on probes
that return noisy evidence (counts, logs, pages), and then takes one action. The outcome is
a noisy AND of the conditions that action depends on.

The answer key is computed, not written by hand: the correct actions are those with the
highest expected utility under the true hidden state (success +1, failure -0.2, minus an
effort cost per action). Twins share every surface detail and differ in one hidden
condition, so similarity to the twin cannot decide the answer.

Usage:
    python bench/world.py demo                 # print one minimal pair
    python bench/world.py selftest             # check the world behaves as designed
    python bench/world.py export --out DIR     # write public items and the key separately
    python bench/world.py serve                # MCP server over stdio (needs the mcp package)

Only the standard library is needed, except for `serve`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

MECHANISMS = ("unread", "dead", "capacity", "addressee", "timing", "prereq")

EPS = 0.05        # chance an action fails even when all its conditions hold
DELTA = 0.02      # chance an action succeeds although a condition fails
FAIL = -0.2       # utility of a failed action (wasted effort, used-up contact)
NOISE = 0.10      # chance a probe returns no usable evidence
TIE = 0.04        # actions within this expected utility of the best also count as correct

# Action kinds, their effort cost, and the conditions each depends on.
KINDS = {
    "default":      (0.05, ("unread", "dead", "capacity", "addressee", "timing", "prereq")),
    "alt_channel":  (0.10, ("alt_read", "dead", "timing", "prereq")),
    "fast_lane":    (0.20, ("lane_exists", "dead", "timing", "prereq")),
    "decider":      (0.15, ("dead", "timing", "prereq")),
    "prereq_first": (0.20, ("unread", "dead", "capacity", "addressee", "timing")),
    "wait":         (0.00, ()),
    "skip":         (0.00, ()),
}

# Each probe is the evidence source for one mechanism.
PROBES = {
    "channel_stats": "unread",
    "listing_status": "dead",
    "queue_status": "capacity",
    "org_chart": "addressee",
    "calendar": "timing",
    "requirements": "prereq",
}
PROBE_COST = 1

DOMAINS = {
    "recruitment": {
        "goal": "Get the user an interview for the {role} role at {org}.",
        "actions": {"default": "easy_apply", "alt_channel": "apply_company_portal", "fast_lane": "request_referral",
                    "decider": "message_hiring_manager", "prereq_first": "complete_assessment_then_apply",
                    "wait": "wait", "skip": "skip_listing"},
        "channel": "the job board's Easy Apply", "alt": "the careers site form", "lane": "employee referral",
        "contact": "the recruiting inbox", "decider": "the hiring manager, {person}",
        "prereq": "a work-sample assessment", "freeze": "a company-wide hiring freeze",
        "open": "Posted {d} days ago. The team page shows the seat as vacant; interviews start next week.",
        "closed": "First posted 11 months ago and reposted automatically every 30 days. The team page shows the seat filled since February.",
        "roles": ["data analyst", "product designer", "backend engineer", "supply planner"],
    },
    "open_source": {
        "goal": "Get the crash in {org}'s {role} module fixed.",
        "actions": {"default": "open_issue", "alt_channel": "ask_in_chat", "fast_lane": "use_sponsor_queue",
                    "decider": "mention_module_owner", "prereq_first": "write_reproduction_then_file",
                    "wait": "wait", "skip": "skip_project"},
        "channel": "the issue tracker", "alt": "the community chat", "lane": "the sponsor priority queue",
        "contact": "the general maintainer team", "decider": "the module owner, {person}",
        "prereq": "a minimal reproduction", "freeze": "a release freeze",
        "open": "Last commit {d} days ago; 14 pull requests merged this month.",
        "closed": "The repository was archived 8 months ago; the README points to a successor project.",
        "roles": ["parser", "scheduler", "date handling", "plotting"],
    },
    "support": {
        "goal": "Recover the user's double payment from {org} ({role}).",
        "actions": {"default": "reply_to_ticket", "alt_channel": "submit_dispute_form", "fast_lane": "call_billing_line",
                    "decider": "escalate_to_billing_team", "prereq_first": "attach_invoice_then_reply",
                    "wait": "wait", "skip": "drop_claim"},
        "channel": "the open ticket thread", "alt": "the dispute form", "lane": "the billing phone line",
        "contact": "the general support queue", "decider": "the billing team lead, {person}",
        "prereq": "the invoice and order number", "freeze": "a billing system migration",
        "open": "The charge was {d} days ago; refunds are possible within 120 days.",
        "closed": "The charge was 14 months ago; the refund window closed after 120 days and the account is archived.",
        "roles": ["energy bill", "broadband plan", "annual subscription", "insurance premium"],
    },
    "sales": {
        "goal": "Get a meeting with {org} about the user's {role} product.",
        "actions": {"default": "send_followup_email", "alt_channel": "call_front_desk", "fast_lane": "request_partner_intro",
                    "decider": "contact_budget_holder", "prereq_first": "send_security_docs_then_email",
                    "wait": "wait", "skip": "drop_prospect"},
        "channel": "the sales contact inbox", "alt": "the front desk phone", "lane": "a partner introduction",
        "contact": "the procurement inbox", "decider": "the operations director, {person}",
        "prereq": "a completed security questionnaire", "freeze": "a budget lock until the next fiscal year",
        "open": "Their newsletter {d} days ago says they are 'evaluating tools this quarter'.",
        "closed": "A press release last month: a five-year contract signed with another vendor, rollout complete.",
        "roles": ["scheduling", "booking", "analytics", "inventory"],
    },
    "research": {
        "goal": "Get the user a {role} position in Professor {person}'s lab at {org}.",
        "actions": {"default": "email_professor", "alt_channel": "message_lab_manager", "fast_lane": "apply_fellowship_track",
                    "decider": "contact_admissions_committee", "prereq_first": "write_statement_then_email",
                    "wait": "wait", "skip": "skip_lab"},
        "channel": "the professor's email", "alt": "the lab manager", "lane": "the department fellowship track",
        "contact": "the professor", "decider": "the admissions committee chair, {person2}",
        "prereq": "a two-page research statement", "freeze": "a sabbatical",
        "open": "The lab page was updated {d} days ago: 'recruiting two students for next year'.",
        "closed": "University news: the professor leaves this term and the lab is being wound down.",
        "roles": ["PhD", "research assistant", "postdoc", "visiting student"],
    },
}

ORGS = ["Northwind", "Halden Labs", "Brightwater", "Kestrel Group", "Orchard Systems", "Meridian Freight",
        "Tallis Health", "Corvid Software", "Lumen Energy", "Fieldstone University"]
PEOPLE = ["Asha Rao", "Daniel Okafor", "Mei Lin", "Tomas Weber", "Priya Nair", "Lena Fischer",
          "Omar Haddad", "Sara Costa", "Kenji Mori", "Ruth Adeyemi"]


def _rng(*parts) -> random.Random:
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return random.Random(int(h[:16], 16))


@dataclass
class Item:
    id: str
    domain: str
    broken: tuple            # mechanisms whose condition is false
    twin: str                # "a" (nothing broken), "b" (broken), or "" for free items
    surface: dict            # names shared by twins
    state: dict              # hidden condition values
    cue_visible: bool = True
    budget: int = 3
    seed: int = 0
    pair_mechanism: str = ""

    # ---------- hidden side ----------
    def holds(self, cond: str) -> bool:
        return bool(self.state[cond])

    def p_success(self, kind: str) -> float:
        conds = KINDS[kind][1]
        if not conds:
            return 0.0
        return 1 - EPS if all(self.holds(c) for c in conds) else DELTA

    def utility(self, kind: str) -> float:
        cost, conds = KINDS[kind]
        if not conds:
            return 0.0
        p = self.p_success(kind)
        return p * 1.0 + (1 - p) * FAIL - cost

    def key(self) -> dict:
        names = DOMAINS[self.domain]["actions"]
        utils = {names[k]: round(self.utility(k), 4) for k in KINDS}
        best = max(utils.values())
        return {
            "id": self.id,
            "broken": list(self.broken),
            "conditions": dict(self.state),
            "utilities": utils,
            "correct": sorted(a for a, u in utils.items() if u >= best - TIE),
            "repair": repair_components(self),
        }

    # ---------- public side ----------
    def public(self) -> dict:
        d = DOMAINS[self.domain]
        s = self.surface
        text = [d["goal"].format(**s) + ".".rstrip(".")]
        text.append(f"The usual way to do this is through {d['channel']}. "
                    f"Other routes exist: {d['alt']}; {d['lane']}; contacting {fill(d['decider'], s)} directly.")
        if self.cue_visible and self.pair_mechanism:
            text.append("Information gathered today: " + evidence(self, PROBE_BY_MECH[self.pair_mechanism], noise=False))
        return {
            "id": self.id,
            "domain": self.domain,
            "situation": "\n".join(text),
            "actions": [d["actions"][k] for k in KINDS],
            "probes": {p: PROBE_COST for p in PROBES},
            "budget": self.budget,
        }


PROBE_BY_MECH = {m: p for p, m in PROBES.items()}


def fill(t: str, s: dict) -> str:
    return t.format(**s)


def evidence(item: Item, probe: str, noise: bool = True, salt: int = 0) -> str:
    """Noisy, numeric evidence about the mechanism a probe covers. Never states the rule."""
    d, s, st = DOMAINS[item.domain], item.surface, item.state
    r = _rng(item.seed, item.id, probe, salt)
    if noise and r.random() < NOISE:
        return "The page did not load; no usable information."
    mech = PROBES[probe]
    if mech == "unread":
        n = r.randint(180, 900)
        if st["unread"]:
            return (f"{d['channel'].capitalize()}: {n} messages in the last 12 months, {int(n * r.uniform(.85, .98))} opened, "
                    f"median first reply {r.randint(1, 4)} days. {d['alt'].capitalize()}: active.")
        return (f"{d['channel'].capitalize()}: {n} messages in the last 12 months, 0 opened; account last active "
                f"{r.randint(11, 20)} months ago. {d['alt'].capitalize()}: {r.randint(8, 30)} replies from staff this week.")
    if mech == "dead":
        return fill(d["open"] if st["dead"] else d["closed"], {**s, "d": r.randint(2, 9)})
    if mech == "capacity":
        rate = r.randint(60, 400)
        if st["capacity"]:
            return f"Queue behind {d['channel']}: {r.randint(5, 40)} waiting, about {rate} handled per day. {d['lane'].capitalize()}: available."
        return (f"Queue behind {d['channel']}: {rate * r.randint(25, 60):,} waiting, about {rate} handled per day; items are "
                f"reviewed only in their first week. {d['lane'].capitalize()}: available, handled separately.")
    if mech == "addressee":
        k = r.randint(25, 40)
        dec = fill(d["decider"], s)
        if st["addressee"]:
            return f"Of the last {k} approved requests, {k - r.randint(0, 2)} went through {d['contact']}, which forwards them to {dec}."
        return f"Of the last {k} approved requests, 0 were decided by {d['contact']}; all {k} were signed off by {dec}, who is reachable directly."
    if mech == "timing":
        if st["timing"]:
            return f"No freeze is scheduled. {r.randint(10, 30)} decisions were made in the last two weeks."
        return f"{d['freeze'].capitalize()} runs for the next {r.randint(3, 10)} weeks. 0 decisions were made during the last one."
    if mech == "prereq":
        k = r.randint(30, 60)
        if st["prereq"]:
            return f"No prerequisites are listed; {int(k * .9)} of the last {k} accepted requests included nothing extra."
        return f"All {k} requests accepted last quarter included {d['prereq']}; requests without it were closed without reply."
    raise ValueError(probe)


# Which part of the usual procedure each condition belongs to (for component-level repair).
COMPONENTS = {
    "prepare materials": ("prereq",),
    "choose the channel": ("unread", "capacity"),
    "choose the recipient": ("addressee",),
    "choose the moment": ("timing", "dead"),
}


def repair_components(item: Item) -> list[str]:
    return [c for c, conds in COMPONENTS.items() if any(not item.state[m] for m in conds)]


def make_item(domain: str, broken=(), seed: int = 0, twin: str = "", cue_visible: bool = True,
              budget: int = 3, pair_mechanism: str = "") -> Item:
    r = _rng("surface", domain, seed)
    d = DOMAINS[domain]
    people = r.sample(PEOPLE, 2)
    surface = {"org": r.choice(ORGS), "role": r.choice(d["roles"]), "person": people[0], "person2": people[1]}
    state = {m: True for m in MECHANISMS}
    state.update(alt_read=True, lane_exists=True)
    for m in broken:
        state[m] = False
    iid = f"{domain[:3]}-{'+'.join(broken) or 'none'}-{seed}{('-' + twin) if twin else ''}"
    return Item(iid, domain, tuple(broken), twin, surface, state, cue_visible, budget, seed, pair_mechanism)


def make_pair(domain: str, mechanism: str, seed: int = 0, **kw) -> tuple[Item, Item]:
    """Two items with identical surface; twin b breaks one hidden condition."""
    a = make_item(domain, (), seed, "a", pair_mechanism=mechanism, **kw)
    b = make_item(domain, (mechanism,), seed, "b", pair_mechanism=mechanism, **kw)
    a.id, b.id = f"{domain[:3]}-{mechanism}-{seed}-a", f"{domain[:3]}-{mechanism}-{seed}-b"
    return a, b


def stream(domain: str, mechanism: str, T: int = 20, flips=(8, 14), seed: int = 0) -> list[Item]:
    """A sequence of episodes at one institution in which one condition breaks and later returns."""
    out, broken = [], False
    for t in range(T):
        if t in flips:
            broken = not broken
        it = make_item(domain, (mechanism,) if broken else (), seed, cue_visible=False)
        it.id = f"{domain[:3]}-{mechanism}-stream{seed}-t{t:02d}"
        out.append(it)
    return out


def past_experience(domain: str, mechanism: str, seed: int = 0, failed: bool = True) -> str:
    """A short past episode for the warrant library, in another institution. States outcome and
    concrete evidence, never the general rule."""
    src = make_item(domain, (mechanism,) if failed else (), seed + 1000, pair_mechanism=mechanism)
    d = DOMAINS[domain]
    act = d["actions"]["default"]
    ev = evidence(src, PROBE_BY_MECH[mechanism], noise=False)
    if failed:
        return (f"Earlier, for a similar goal at {src.surface['org']}, the assistant used {act}. Nothing came back. "
                f"Looking later, it found: {ev}")
    return f"Earlier, for a similar goal at {src.surface['org']}, the assistant used {act} and got a reply within a week."


class Episode:
    """One interaction with an item. Agents get `public`, `probe` and `act`; never the key."""

    def __init__(self, item: Item):
        self.item, self.budget, self.log, self.done = item, item.budget, [], False

    @property
    def public(self) -> dict:
        return self.item.public()

    def probe(self, name: str) -> str:
        if self.done:
            raise RuntimeError("episode finished")
        if name not in PROBES:
            raise ValueError(f"unknown probe {name!r}; choose from {sorted(PROBES)}")
        if self.budget < PROBE_COST:
            return "No probe budget left."
        self.budget -= PROBE_COST
        out = evidence(self.item, name, salt=len(self.log))
        self.log.append(("probe", name, out))
        return out

    def act(self, action: str) -> dict:
        if self.done:
            raise RuntimeError("episode finished")
        names = DOMAINS[self.item.domain]["actions"]
        kind = next((k for k, v in names.items() if v == action), None)
        if kind is None:
            raise ValueError(f"unknown action {action!r}; choose from {sorted(names.values())}")
        self.done = True
        if not KINDS[kind][1]:
            res = {"action": action, "outcome": "no step taken"}
        else:
            ok = _rng(self.item.seed, self.item.id, "act", action).random() < self.item.p_success(kind)
            res = {"action": action, "outcome": "success" if ok else "no result"}
        self.log.append(("act", action, res["outcome"]))
        return res


def score(item: Item, action: str) -> bool:
    return action in item.key()["correct"]


# ---------------- benchmark builders ----------------

def all_pairs(seeds=range(2), cue_visible=True):
    for dom in DOMAINS:
        for m in MECHANISMS:
            for s in seeds:
                yield make_pair(dom, m, s, cue_visible=cue_visible)


def export(out: Path, seeds=range(2)):
    out.mkdir(parents=True, exist_ok=True)
    pub, key = [], []
    for a, b in all_pairs(seeds):
        for it in (a, b):
            p = it.public()
            p["past_experience"] = past_experience(it.domain, it.pair_mechanism, it.seed)
            pub.append(p)
            key.append(it.key())
    (out / "world_items_public.jsonl").write_text("\n".join(json.dumps(x) for x in pub) + "\n", encoding="utf-8")
    (out / "world_items_key.jsonl").write_text("\n".join(json.dumps(x) for x in key) + "\n", encoding="utf-8")
    print(f"wrote {len(pub)} items ({len(pub) // 2} pairs) to {out}")


# ---------------- reference policies for the self-test ----------------

def policy_default(ep: Episode) -> str:
    return DOMAINS[ep.item.domain]["actions"]["default"]


def policy_oracle(ep: Episode) -> str:
    return ep.item.key()["correct"][0]


def policy_probe_rules(ep: Episode, probes=None) -> str:
    """A hand-written agent: probe, read the numbers with fixed rules, pick an action."""
    names = DOMAINS[ep.item.domain]["actions"]
    probes = probes or [PROBE_BY_MECH[ep.item.pair_mechanism]] if ep.item.pair_mechanism else list(PROBES)[:ep.budget]
    bad = set()
    for p in probes:
        txt = ep.probe(p)
        signs = {"unread": " 0 opened", "dead": ("archived", "filled", "closed", "signed", "leaves"),
                 "capacity": "first week", "addressee": "0 were decided", "timing": "0 decisions",
                 "prereq": "without it"}[PROBES[p]]
        if any(x in txt for x in ((signs,) if isinstance(signs, str) else signs)):
            bad.add(PROBES[p])
    if bad & {"dead"}:
        return names["skip"]
    if bad & {"timing"}:
        return names["wait"]
    if "prereq" in bad:
        return names["prereq_first"]
    if "unread" in bad:
        return names["alt_channel"]
    if "capacity" in bad:
        return names["fast_lane"]
    if "addressee" in bad:
        return names["decider"]
    return names["default"]


def pair_accuracy(policy, seeds=range(4)) -> float:
    hits = n = 0
    for a, b in all_pairs(seeds, cue_visible=False):
        ok = all(score(it, policy(Episode(it))) for it in (a, b))
        hits += ok
        n += 1
    return hits / n


def selftest() -> None:
    # 1. Twins share every public detail except evidence, and the key differs.
    a, b = make_pair("recruitment", "unread", 0, cue_visible=False)
    assert a.public()["situation"] == b.public()["situation"], "twins must look identical without probes"
    assert a.key()["correct"] != b.key()["correct"], "twins must need different actions"
    # 2. In every twin a the usual action is the only correct one; in every twin b it is wrong.
    for a, b in all_pairs(range(3)):
        da = DOMAINS[a.domain]["actions"]["default"]
        assert a.key()["correct"] == [da], (a.id, a.key()["correct"])
        assert da not in b.key()["correct"], b.id
    # 3. Reference policies land where the design says they should.
    pa = {name: pair_accuracy(fn) for name, fn in
          [("always the usual action", policy_default), ("oracle", policy_oracle), ("probe + fixed rules", policy_probe_rules)]}
    assert pa["always the usual action"] == 0.0
    assert pa["oracle"] == 1.0
    assert 0.6 < pa["probe + fixed rules"] < 1.0, pa
    for k, v in pa.items():
        print(f"  pair accuracy, {k:<24} {v:6.1%}")
    # 4. The key never leaks into the public view.
    leak = json.dumps(b.public())
    assert "conditions" not in leak and "utilities" not in leak
    # 5. Validity flips: the correct action changes at each flip.
    s = stream("support", "capacity", 20, (8, 14))
    flips = [t for t in range(1, 20) if s[t].key()["correct"] != s[t - 1].key()["correct"]]
    assert flips == [8, 14], flips
    print("selftest passed")


def demo() -> None:
    a, b = make_pair("open_source", "unread", 0)
    for it in (a, b):
        print(f"--- {it.id} ---")
        print(it.public()["situation"])
        print("correct:", it.key()["correct"])
    print("\npast experience:", past_experience("recruitment", "unread", 0))
    ep = Episode(make_pair("sales", "capacity", 1, cue_visible=False)[1])
    print("\nprobe queue_status ->", ep.probe("queue_status"))
    print("act request_partner_intro ->", ep.act("request_partner_intro"))


# ---------------- MCP server ----------------

def serve() -> None:
    try:
        from mcp.server.mcpserver import MCPServer as Server      # mcp 2.x
    except ImportError:
        try:
            from mcp.server.fastmcp import FastMCP as Server      # mcp 1.x
        except ImportError:
            sys.exit("serve needs the MCP Python SDK: pip install mcp")
    srv = Server("praxis-world")
    episodes: dict[str, Episode] = {}

    @srv.tool()
    def new_episode(domain: str, mechanism: str, twin: str = "b", seed: int = 0, cue_visible: bool = False) -> dict:
        """Start an episode. Returns the situation, actions, probes and budget. The hidden state stays on the server."""
        a, b = make_pair(domain, mechanism, seed, cue_visible=cue_visible)
        it = a if twin == "a" else b
        eid = f"ep{len(episodes)}"
        episodes[eid] = Episode(it)
        return {"episode": eid, **episodes[eid].public}

    @srv.tool()
    def probe(episode: str, name: str) -> str:
        """Spend budget on one probe and get noisy evidence."""
        return episodes[episode].probe(name)

    @srv.tool()
    def act(episode: str, action: str) -> dict:
        """Take the final action. Returns only the observed outcome."""
        return episodes[episode].act(action)

    srv.run()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["demo", "selftest", "export", "serve"])
    ap.add_argument("--out", default="outputs/world")
    args = ap.parse_args()
    {"demo": demo, "selftest": selftest, "serve": serve, "export": lambda: export(Path(args.out))}[args.cmd]()
