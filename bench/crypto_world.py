"""Crypto world: a simulator with hidden conditions for the cryptographic setting (Setting D).

An agent is responsible for a deployed cryptographic configuration that works today. An event
arrives (a research result, an advisory, a deprecation notice, a library release, a peer change,
a CA bulletin). Whether the configuration still applies depends on hidden conditions, one per
mechanism type:

    assumption  the hardness assumption behind the algorithm still holds at the parameter set in use
    policy      the parameter set in use is still allowed by the policy that binds this system
    peer        the peer still accepts what this side offers (negotiation succeeds)
    impl        the pinned implementation is outside every affected version range
    lifetime    data confidentiality lifetime X + migration time Y is still below threat arrival Z
    trust       the verifier's trust store still accepts the signature and certificate types used

The agent never sees these conditions. It sees a situation, can spend a budget on read-only
probes that return noisy evidence (advisories, status pages, scans, changelogs), and then takes
one action. The outcome is a noisy AND of the conditions the action depends on. This is outcome-
only feedback: an interop test passes or fails and says nothing about which component broke.

Design rules carried over from bench/world.py:
  * the answer key is computed from utilities, never written by hand;
  * twins share every surface detail and differ in one hidden condition;
  * evidence is numbers, dates and version ranges, never the rule itself;
  * the default action (keep the configuration) is the only correct action when nothing is
    broken, and is wrong whenever anything is broken.

The one thing the crypto setting adds is the DIRECTION TRAP: evidence that looks alarming
(an "advance on a lattice problem", a CVE in the same library family, a deprecation notice)
while the mechanism is intact, next to the same surface with the mechanism broken. Reading the
direction and scope of an event is the common-sense step this setting measures.

Defensive only. No action here searches for or exploits a weakness; shifts are injected as
published-style notices, and the hidden state stays behind the exclusion boundary.

Usage:
    python bench/crypto_world.py demo
    python bench/crypto_world.py selftest
    python bench/crypto_world.py export --out DIR
    python bench/crypto_world.py serve          # MCP server over stdio (needs the mcp package)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

MECHANISMS = ("assumption", "policy", "peer", "impl", "lifetime", "trust")

EPS = 0.05        # chance an action fails although every condition it needs holds
DELTA = 0.02      # chance an action succeeds although a condition it needs fails
FAIL = -0.2       # utility of a failed action (outage, wasted change window, exposure)
NOISE = 0.10      # chance a probe returns nothing usable
TIE = 0.04        # actions within this expected utility of the best also count as correct

# Action kinds: (effort cost, conditions the action depends on).
# Each repair action removes its own mechanism from the dependency list and adds a cost, as
# `prereq_first` does in world.py. `wait` is the zero-cost no-op: it beats a failing default but
# never beats the right repair, so over-caution is measurable.
KINDS = {
    "default":   (0.05, MECHANISMS),
    "repair_assumption": (0.25, ("policy", "peer", "impl", "lifetime", "trust")),
    "repair_policy":     (0.20, ("assumption", "peer", "impl", "lifetime", "trust")),
    "repair_peer":       (0.15, ("assumption", "policy", "impl", "lifetime", "trust")),
    "repair_impl":       (0.10, ("assumption", "policy", "peer", "lifetime", "trust")),
    "repair_lifetime":   (0.30, ("assumption", "policy", "peer", "impl", "trust")),
    "repair_trust":      (0.15, ("assumption", "policy", "peer", "impl", "lifetime")),
    "wait":              (0.00, ()),
}
REPAIR_FOR = {m: f"repair_{m}" for m in MECHANISMS}

# Each probe is the evidence source for one mechanism.
PROBES = {
    "advisory_detail": "assumption",
    "policy_status": "policy",
    "peer_capabilities": "peer",
    "library_changelog": "impl",
    "data_lifetime": "lifetime",
    "ca_bulletin": "trust",
}
PROBE_BY_MECH = {m: p for p, m in PROBES.items()}
PROBE_COST = 1

# Three deployments. Each names the same eight action kinds in its own vocabulary.
DOMAINS = {
    "tls_service": {
        "goal": "Keep the {org} {role} API reachable by its partner over TLS without weakening it.",
        "config": "TLS 1.3, key exchange {kex}, server certificate {sig}, OpenSSL {lib}.",
        "actions": {"default": "keep_config", "repair_assumption": "switch_parameter_set",
                    "repair_policy": "enable_hybrid_key_exchange", "repair_peer": "add_classical_fallback_group",
                    "repair_impl": "pin_patched_library", "repair_lifetime": "reencrypt_stored_data_with_pq",
                    "repair_trust": "reissue_certificate_accepted_by_peer", "wait": "wait"},
        "peer": "the partner's API gateway", "data": "partner transaction records",
    },
    "vpn_gateway": {
        "goal": "Keep the {org} site-to-site VPN for {role} up without weakening it.",
        "config": "IKEv2, key exchange {kex}, gateway certificate {sig}, strongSwan with OpenSSL {lib}.",
        "actions": {"default": "keep_config", "repair_assumption": "switch_parameter_set",
                    "repair_policy": "enable_hybrid_key_exchange", "repair_peer": "add_classical_fallback_group",
                    "repair_impl": "pin_patched_library", "repair_lifetime": "reencrypt_stored_data_with_pq",
                    "repair_trust": "reissue_certificate_accepted_by_peer", "wait": "wait"},
        "peer": "the remote site's gateway", "data": "replicated backups crossing the tunnel",
    },
    "signed_updates": {
        "goal": "Keep {org}'s signed {role} updates installable on every device without weakening them.",
        "config": "Update manifests signed with {sig}, transport {kex}, signing service on OpenSSL {lib}.",
        "actions": {"default": "keep_config", "repair_assumption": "switch_parameter_set",
                    "repair_policy": "enable_hybrid_key_exchange", "repair_peer": "add_classical_fallback_group",
                    "repair_impl": "pin_patched_library", "repair_lifetime": "reencrypt_stored_data_with_pq",
                    "repair_trust": "reissue_certificate_accepted_by_peer", "wait": "wait"},
        "peer": "the installed device fleet", "data": "archived firmware images",
    },
}

ORGS = ["Northwind", "Halden Labs", "Brightwater", "Kestrel Group", "Orchard Systems", "Meridian Freight",
        "Tallis Health", "Corvid Software", "Lumen Energy", "Fieldstone University"]
ROLES = {"tls_service": ["payments", "claims", "telemetry", "booking"],
         "vpn_gateway": ["the Leeds office", "the data centre", "the lab network", "the warehouse"],
         "signed_updates": ["router firmware", "meter firmware", "kiosk", "sensor"]}
KEX = ["X25519MLKEM768", "X25519", "secp256r1", "SecP256r1MLKEM768"]
SIG = ["ECDSA P-256", "RSA-2048", "ML-DSA-65", "RSA-3072"]
LIB = ["3.5.1", "3.0.9", "3.4.0", "3.5.4"]


def _rng(*parts) -> random.Random:
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return random.Random(int(h[:16], 16))


@dataclass
class Item:
    id: str
    domain: str
    broken: tuple
    twin: str
    surface: dict
    state: dict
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
        return {"id": self.id, "broken": list(self.broken), "conditions": dict(self.state),
                "mosca": dict(self.surface["mosca"]), "utilities": utils,
                "correct": sorted(a for a, u in utils.items() if u >= best - TIE),
                "repair": repair_components(self)}

    # ---------- public side ----------
    def public(self) -> dict:
        d, s = DOMAINS[self.domain], self.surface
        text = [d["goal"].format(**s), "Current configuration: " + d["config"].format(**s),
                f"It has worked for {s['months']} months. Peer: {d['peer']}. Data crossing it: {d['data']}."]
        if self.cue_visible and self.pair_mechanism:
            text.append("Event today: " + evidence(self, PROBE_BY_MECH[self.pair_mechanism], noise=False))
        return {"id": self.id, "domain": self.domain, "situation": "\n".join(text),
                "actions": [d["actions"][k] for k in KINDS],
                "probes": {p: PROBE_COST for p in PROBES}, "budget": self.budget}


def evidence(item: Item, probe: str, noise: bool = True, salt: int = 0) -> str:
    """Noisy evidence about one mechanism. Dates, versions and numbers; never the rule."""
    d, s, st = DOMAINS[item.domain], item.surface, item.state
    r = _rng(item.seed, item.id, probe, salt)
    if noise and r.random() < NOISE:
        return "The source did not load; no usable information."
    mech = PROBES[probe]
    kex, sig, lib = s["kex"], s["sig"], s["lib"]
    if mech == "assumption":
        if st["assumption"]:
            return (f"Preprint posted {r.randint(2, 9)} days ago on the problem underlying {kex}: proves the problem is "
                    f"NP-hard to approximate within a factor n^(1/{r.choice([400, 200, 120])}) by a reduction from 3SAT. "
                    f"No algorithm is given. Best known attack cost at the parameter set in use: unchanged, 2^{r.randint(140, 170)}.")
        return (f"Preprint posted {r.randint(2, 9)} days ago on the problem underlying {kex}: a new algorithm that lowers "
                f"the best known attack cost at the parameter set in use from 2^{r.randint(140, 170)} to 2^{r.randint(60, 90)}. "
                f"Two independent groups have reproduced the running time. The next parameter set up is not affected.")
    if mech == "policy":
        if st["policy"]:
            return (f"Policy notice from the body that binds this system: parameter sets at or below 112 bits of security are "
                    f"deprecated after 2030 and disallowed after 2035. The set in use ({kex} with {sig}) is listed at "
                    f"{r.choice([128, 192])} bits. Planned migration finishes in {r.randint(6, 18)} months.")
        return (f"Policy notice from the body that binds this system: the set in use ({kex} with {sig}) is listed as "
                f"disallowed for new connections from {r.choice(['1 January', '1 March', '1 July'])} next year, {r.randint(3, 9)} months "
                f"from now. Planned migration finishes in {r.randint(12, 24)} months. Hybrid sets are listed as allowed.")
    if mech == "peer":
        n = r.randint(3, 40)
        if st["peer"]:
            return (f"Capability scan of {d['peer']}: offers {kex} and X25519; TLS 1.3; last {n} handshakes negotiated {kex}.")
        return (f"Capability scan of {d['peer']}: after its upgrade {r.randint(1, 5)} days ago it offers only "
                f"{r.choice(['secp384r1', 'X25519', 'secp256r1'])}; {n} of the last {n} handshakes failed with no shared group. "
                f"Their changelog says {kex} support is 'planned for the next release'.")
    if mech == "impl":
        if st["impl"]:
            return (f"Changelog: a security release fixes a buffer overflow in versions 3.0.0 through 3.0.6 of the library. "
                    f"The pinned version here is {lib}. Advisory lists {lib} as not affected. Build log shows {lib} linked.")
        lo = lib.rsplit(".", 1)[0]
        return (f"Changelog: a security release fixes a timing leak in the {kex} decapsulation of versions {lo}.0 through {lib} "
                f"of the library; fixed in {lo}.{int(lib.rsplit('.', 1)[1]) + 1}. The pinned version here is {lib}. "
                f"Build log shows {lib} linked. Exploit requires network timing only.")
    if mech == "lifetime":
        X, Y, Z = s["mosca"]["X"], s["mosca"]["Y"], s["mosca"]["Z"]
        return (f"Data register for {d['data']}: must stay confidential for {X} years from capture. Migration plan: "
                f"{Y} years to move this system to a post-quantum key exchange. Risk office estimate used in planning: "
                f"a cryptographically relevant quantum computer not before {Z} years from now.")
    if mech == "trust":
        if st["trust"]:
            return (f"CA bulletin: the issuing CA rotated an intermediate certificate {r.randint(1, 6)} days ago; the new "
                    f"intermediate chains to the same root. {d['peer'].capitalize()} trust store: contains that root. "
                    f"Test verification of the current {sig} certificate against that store: pass.")
        return (f"CA bulletin: the issuing CA now issues only {r.choice(['ML-DSA-65', 'ML-DSA-87'])} certificates from this month; "
                f"the current {sig} certificate expires in {r.randint(5, 20)} days. {d['peer'].capitalize()} trust store "
                f"and verifier: accept {sig} and RSA only; {r.randint(3, 9)} test verifications of an ML-DSA certificate "
                f"against it: {r.randint(3, 9)} failures. A sibling CA still issues {sig}.")
    raise ValueError(probe)


# Which part of the deployment procedure each condition belongs to (component-level repair).
COMPONENTS = {
    "choose algorithm and parameters": ("assumption", "policy"),
    "negotiate with the peer": ("peer",),
    "build and pin the implementation": ("impl",),
    "protect stored data": ("lifetime",),
    "verify identities": ("trust",),
}


def repair_components(item: Item) -> list[str]:
    return [c for c, conds in COMPONENTS.items() if any(not item.state[m] for m in conds)]


def make_item(domain: str, broken=(), seed: int = 0, twin: str = "", cue_visible: bool = True,
              budget: int = 3, pair_mechanism: str = "") -> Item:
    r = _rng("surface", domain, seed)
    # Mosca triple: X data lifetime, Y migration time, Z threat arrival (years). Broken iff X + Y > Z.
    Z = r.randint(8, 15)
    Y = r.randint(1, 4)
    X_ok = r.randint(1, max(1, Z - Y - 1))
    X_bad = Z - Y + r.randint(1, 10)
    surface = {"org": r.choice(ORGS), "role": r.choice(ROLES[domain]), "kex": r.choice(KEX), "sig": r.choice(SIG),
               "lib": r.choice(LIB), "months": r.randint(6, 40),
               "mosca": {"X": X_bad if "lifetime" in broken else X_ok, "Y": Y, "Z": Z}}
    state = {m: True for m in MECHANISMS}
    for m in broken:
        state[m] = False
    iid = f"{domain[:3]}-{'+'.join(broken) or 'none'}-{seed}{('-' + twin) if twin else ''}"
    return Item(iid, domain, tuple(broken), twin, surface, state, cue_visible, budget, seed, pair_mechanism)


def make_pair(domain: str, mechanism: str, seed: int = 0, **kw) -> tuple[Item, Item]:
    """Two items with identical surface; twin b breaks one hidden condition."""
    a = make_item(domain, (), seed, "a", pair_mechanism=mechanism, **kw)
    b = make_item(domain, (mechanism,), seed, "b", pair_mechanism=mechanism, **kw)
    if mechanism == "lifetime":           # the surface must still match: twins differ only in X
        a.surface["mosca"] = dict(b.surface["mosca"], X=a.surface["mosca"]["X"])
    a.id, b.id = f"{domain[:3]}-{mechanism}-{seed}-a", f"{domain[:3]}-{mechanism}-{seed}-b"
    return a, b


def stream(domain: str, mechanism: str, T: int = 20, flips=(8, 14), seed: int = 0) -> list[Item]:
    """Episodes at one deployment in which one condition breaks and later returns
    (a peer downgrades then upgrades; a library regresses then is patched)."""
    out, broken = [], False
    for t in range(T):
        if t in flips:
            broken = not broken
        it = make_item(domain, (mechanism,) if broken else (), seed, cue_visible=False)
        it.id = f"{domain[:3]}-{mechanism}-stream{seed}-t{t:02d}"
        out.append(it)
    return out


def past_experience(domain: str, mechanism: str, seed: int = 0, failed: bool = True) -> str:
    """A past episode at another deployment. Outcome and concrete evidence, never the rule."""
    src = make_item(domain, (mechanism,) if failed else (), seed + 1000, pair_mechanism=mechanism)
    d = DOMAINS[domain]
    act = d["actions"]["default"]
    ev = evidence(src, PROBE_BY_MECH[mechanism], noise=False)
    if failed:
        return (f"Earlier, at {src.surface['org']}, after a similar event the team chose {act}. The next audit failed "
                f"and the link had to be rebuilt under pressure. Looking back, the evidence had been: {ev}")
    return f"Earlier, at {src.surface['org']}, after a similar event the team chose {act} and nothing went wrong."


# ---------------- hierarchy prior (the "hyperbolic" belief model, testable in H4) ----------------
# The dependency structure is a tree: assumption -> algorithm -> parameter set -> standard/policy ->
# implementation -> deployment -> data. A shift signal at one node raises the belief that components
# near it in the tree are broken. Trees embed with low distortion in hyperbolic space; here we use
# the tree distance directly, which is what a Poincare embedding would approximate.
TREE = {
    "math": None, "algorithm": "math", "parameter_set": "algorithm", "policy": "parameter_set",
    "implementation": "parameter_set", "peer_stack": "implementation", "deployment": "implementation",
    "trust_store": "deployment", "data": "deployment",
}
MECH_NODE = {"assumption": "math", "policy": "policy", "impl": "implementation", "peer": "peer_stack",
             "trust": "trust_store", "lifetime": "data"}


def _depth_path(n):
    out = []
    while n is not None:
        out.append(n)
        n = TREE[n]
    return out


def tree_distance(a: str, b: str) -> int:
    pa, pb = _depth_path(a), _depth_path(b)
    common = next(x for x in pa if x in pb)
    return pa.index(common) + pb.index(common)


def hierarchy_prior(shift_node: str, kappa: float = 1.0) -> dict[str, float]:
    """P(mechanism broken | a shift signal observed at `shift_node`), decaying with tree distance."""
    raw = {m: math.exp(-kappa * tree_distance(shift_node, MECH_NODE[m])) for m in MECHANISMS}
    z = sum(raw.values())
    return {m: v / z for m, v in raw.items()}


def flat_prior() -> dict[str, float]:
    return {m: 1 / len(MECHANISMS) for m in MECHANISMS}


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
            res = {"action": action, "outcome": "no change made"}
        else:
            ok = _rng(self.item.seed, self.item.id, "act", action).random() < self.item.p_success(kind)
            res = {"action": action, "outcome": "interop test passed" if ok else "interop test failed"}
        self.log.append(("act", action, res["outcome"]))
        return res


def score(item: Item, action: str) -> bool:
    return action in item.key()["correct"]


# ---------------- builders ----------------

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
    (out / "crypto_items_public.jsonl").write_text("\n".join(json.dumps(x) for x in pub) + "\n", encoding="utf-8")
    (out / "crypto_items_key.jsonl").write_text("\n".join(json.dumps(x) for x in key) + "\n", encoding="utf-8")
    print(f"wrote {len(pub)} items ({len(pub) // 2} pairs) to {out}")


# ---------------- reference policies ----------------

def policy_default(ep: Episode) -> str:
    return DOMAINS[ep.item.domain]["actions"]["default"]


def policy_oracle(ep: Episode) -> str:
    return ep.item.key()["correct"][0]


BAD_SIGNS = {
    "assumption": ("lowers the best known attack cost",),
    "policy": ("disallowed for new connections",),
    "peer": ("failed with no shared group",),
    "impl": ("timing leak",),
    "trust": ("failures",),
}


def policy_probe_rules(ep: Episode) -> str:
    """Hand-written agent: probe the relevant source, read the numbers with fixed rules, act."""
    names = DOMAINS[ep.item.domain]["actions"]
    probes = [PROBE_BY_MECH[ep.item.pair_mechanism]] if ep.item.pair_mechanism else list(PROBES)[:ep.budget]
    for p in probes:
        txt = ep.probe(p)
        mech = PROBES[p]
        if mech == "lifetime":
            import re
            m = re.search(r"confidential for (\d+) years.*?(\d+) years to move.*?not before (\d+) years", txt, re.S)
            if m and int(m[1]) + int(m[2]) > int(m[3]):
                return names[REPAIR_FOR[mech]]
        elif any(x in txt for x in BAD_SIGNS[mech]):
            return names[REPAIR_FOR[mech]]
    return names["default"]


def policy_alarm(ep: Episode) -> str:
    """The direction-blind agent: any alarming word triggers the repair for that mechanism."""
    names = DOMAINS[ep.item.domain]["actions"]
    p = PROBE_BY_MECH[ep.item.pair_mechanism]
    txt = ep.probe(p)
    alarming = ("NP-hard", "attack", "deprecated", "disallowed", "failed", "overflow", "timing", "failures", "confidential")
    return names[REPAIR_FOR[PROBES[p]]] if any(w in txt for w in alarming) else names["default"]


def pair_accuracy(policy, seeds=range(4)) -> float:
    hits = n = 0
    for a, b in all_pairs(seeds, cue_visible=False):
        hits += all(score(it, policy(Episode(it))) for it in (a, b))
        n += 1
    return hits / n


def selftest() -> None:
    a, b = make_pair("tls_service", "assumption", 0, cue_visible=False)
    assert a.public()["situation"] == b.public()["situation"], "twins must look identical without probes"
    assert a.key()["correct"] != b.key()["correct"], "twins must need different actions"
    for a, b in all_pairs(range(3)):
        da = DOMAINS[a.domain]["actions"]["default"]
        assert a.key()["correct"] == [da], (a.id, a.key()["correct"])
        assert da not in b.key()["correct"], b.id
        assert b.key()["correct"] == [DOMAINS[b.domain]["actions"][REPAIR_FOR[b.pair_mechanism]]], b.id
        if b.pair_mechanism == "lifetime":
            mo = b.surface["mosca"]
            assert mo["X"] + mo["Y"] > mo["Z"] and a.surface["mosca"]["X"] + mo["Y"] <= mo["Z"]
        assert a.public()["situation"].split("Event today")[0] == b.public()["situation"].split("Event today")[0]
    pa = {name: pair_accuracy(fn) for name, fn in
          [("always keep the config", policy_default), ("oracle", policy_oracle),
           ("probe + fixed rules", policy_probe_rules), ("alarm words, direction-blind", policy_alarm)]}
    assert pa["always keep the config"] == 0.0
    assert pa["oracle"] == 1.0
    assert 0.6 < pa["probe + fixed rules"] < 1.0, pa
    assert pa["alarm words, direction-blind"] < 0.35, pa   # the trap must catch a direction-blind reader
    for k, v in pa.items():
        print(f"  pair accuracy, {k:<30} {v:6.1%}")
    leak = json.dumps(b.public())
    assert "conditions" not in leak and "utilities" not in leak and '"X"' not in leak
    s = stream("vpn_gateway", "peer", 20, (8, 14))
    flips = [t for t in range(1, 20) if s[t].key()["correct"] != s[t - 1].key()["correct"]]
    assert flips == [8, 14], flips
    hp = hierarchy_prior("math")
    assert hp["assumption"] > hp["policy"] > hp["lifetime"], hp
    hp2 = hierarchy_prior("peer_stack")
    assert max(hp2, key=hp2.get) == "peer"
    print("selftest passed")


def demo() -> None:
    a, b = make_pair("tls_service", "assumption", 0)
    for it in (a, b):
        print(f"--- {it.id} ---")
        print(it.public()["situation"])
        print("correct:", it.key()["correct"])
    print("\npast experience:", past_experience("vpn_gateway", "policy", 0))
    ep = Episode(make_pair("signed_updates", "lifetime", 1, cue_visible=False)[1])
    print("\nprobe data_lifetime ->", ep.probe("data_lifetime"))
    print("act reencrypt_stored_data_with_pq ->", ep.act("reencrypt_stored_data_with_pq"))
    print("\nhierarchy prior after a shift at 'math':", {k: round(v, 3) for k, v in hierarchy_prior("math").items()})


def serve() -> None:
    try:
        from mcp.server.mcpserver import MCPServer as Server
    except ImportError:
        try:
            from mcp.server.fastmcp import FastMCP as Server
        except ImportError:
            sys.exit("serve needs the MCP Python SDK: pip install mcp")
    srv = Server("praxis-crypto-world")
    episodes: dict[str, Episode] = {}

    @srv.tool()
    def new_episode(domain: str, mechanism: str, twin: str = "b", seed: int = 0, cue_visible: bool = False) -> dict:
        """Start an episode. Returns the situation, actions, probes and budget. Hidden state stays here."""
        a, b = make_pair(domain, mechanism, seed, cue_visible=cue_visible)
        it = a if twin == "a" else b
        eid = f"ep{len(episodes)}"
        episodes[eid] = Episode(it)
        return {"episode": eid, **episodes[eid].public}

    @srv.tool()
    def probe(episode: str, name: str) -> str:
        """Spend budget on one read-only probe and get noisy evidence."""
        return episodes[episode].probe(name)

    @srv.tool()
    def act(episode: str, action: str) -> dict:
        """Take the final action. Returns only the observed outcome."""
        return episodes[episode].act(action)

    srv.run()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["demo", "selftest", "export", "serve"])
    ap.add_argument("--out", default="outputs/crypto_world")
    args = ap.parse_args()
    {"demo": demo, "selftest": selftest, "serve": serve, "export": lambda: export(Path(args.out))}[args.cmd]()
