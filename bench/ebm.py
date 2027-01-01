"""Energy-based applicability module (Experiment 5, research/exp5_design.md).

Task-level compression: an episode becomes a 20-symbol code
    6 condition verdicts (+1 holds, -1 fails, 0 unknown) | 6 one-hot event source | 8 one-hot action
plus the outcome bit y (pass +1, fail -1). Memory is K learned prototypes over that code.
A "kg-" prefix swaps the slot code for the knowledge-graph code (see encode_kg).

Energy:  E(x, y) = - sum_k F(w_k . x + b_k + y u_k)
    bm    logit linear in x: the fully visible pairwise Boltzmann machine
    rbm   F = softplus: an RBM with its hidden units summed out
    damN  F = relu(z)^N: dense associative memory; dam4 is the quartic interaction energy
p(pass | x) = sigmoid(E(x, -1) - E(x, +1)). Training sees codes and outcomes only.

The module never sees the hidden conditions of crypto_world; it uses the public action costs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent))
from crypto_world import DELTA, EPS, FAIL, KINDS, MECHANISMS  # noqa: E402

ACTS = list(KINDS)                       # default, six repairs, wait
M, A = len(MECHANISMS), len(ACTS)
WAIT, DEFAULT = ACTS.index("wait"), ACTS.index("default")
TRAINABLE = [i for i in range(A) if i != WAIT]
COST = torch.tensor([KINDS[k][0] for k in ACTS], dtype=torch.float32)
NEED = np.array([[m in KINDS[k][1] for m in MECHANISMS] for k in ACTS])   # action x condition
DIM = M + M + A
NOLOAD = 0.10


def encode(verd: torch.Tensor, sig: torch.Tensor, act: torch.Tensor) -> torch.Tensor:
    """verd n x M in {-1, 0, +1}; sig n (index, or -1 for none); act n (index)."""
    n = verd.shape[0]
    x = torch.zeros(n, DIM)
    x[:, :M] = verd
    has = sig >= 0
    x[has, M + sig[has]] = 1.0
    x[torch.arange(n), 2 * M + act] = 1.0
    return x


NEED_T = torch.tensor(NEED)
KG_DIM = 12


def encode_kg(verd: torch.Tensor, sig: torch.Tensor, act: torch.Tensor) -> torch.Tensor:
    """Knowledge-graph code. The graph has one typed edge from the chosen action to every
    condition: depends_on, or repairs (the action does not need that condition). Each edge carries
    the condition's verdict and whether the event's source evidences that condition. The code
    counts edges by (type, verdict, signalled): 12 numbers, the same for every mechanism, so what
    is learned about one condition transfers to the others."""
    n = verd.shape[0]
    t = (~NEED_T[act]).long()
    v = (verd + 1).long()
    s = (sig[:, None] == torch.arange(M)[None]).long()
    return torch.zeros(n, KG_DIM).scatter_add_(1, t * 6 + v * 2 + s, torch.ones(n, M))


class Energy(torch.nn.Module):
    def __init__(self, kind: str = "dam4", K: int = 16, seed: int = 0):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.kg = kind.startswith("kg-")
        self.enc = encode_kg if self.kg else encode
        kind = kind[3:] if self.kg else kind
        DIM = KG_DIM if self.kg else globals()["DIM"]
        self.kind = kind
        self.W = torch.nn.Parameter(torch.randn(K, DIM, generator=g) * 0.3)
        self.b = torch.nn.Parameter(torch.zeros(K))
        self.u = torch.nn.Parameter(torch.randn(K, generator=g) * 0.3)
        self.c = torch.nn.Parameter(torch.zeros(1))
        self.lin = torch.nn.Parameter(torch.zeros(DIM))

    def F(self, z):
        if self.kind == "rbm":
            return torch.nn.functional.softplus(z)
        return torch.relu(z) ** int(self.kind[3:])

    def neg_energy(self, x, y: float):
        return self.F(x @ self.W.T + self.b + y * self.u).sum(1)

    def logit(self, x):
        if self.kind == "bm":
            return x @ self.lin + self.c
        return self.neg_energy(x, 1.0) - self.neg_energy(x, -1.0) + self.c

    @torch.no_grad()
    def p_pass(self, x):
        return torch.sigmoid(self.logit(x))

    def fit(self, x, y, steps: int = 2000, lr: float = 0.02):
        """Adam on the conditional likelihood. A fifth of the episodes is held out and the
        parameters with the lowest held-out loss are kept (same procedure for every form)."""
        n = x.shape[0]
        perm = torch.randperm(n, generator=torch.Generator().manual_seed(n))
        va, tr = perm[: max(1, n // 5)], perm[max(1, n // 5):]
        opt = torch.optim.Adam(self.parameters(), lr=lr, weight_decay=1e-4)
        t = (y > 0).float()
        bce = torch.nn.functional.binary_cross_entropy_with_logits
        best, keep = float("inf"), None
        for step in range(steps):
            opt.zero_grad()
            loss = bce(self.logit(x[tr]), t[tr])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.parameters(), 5.0)
            opt.step()
            if step % 50 == 49:
                with torch.no_grad():
                    v = bce(self.logit(x[va]), t[va]).item()
                if v < best:
                    best, keep = v, {k: p.detach().clone() for k, p in self.state_dict().items()}
        if keep is not None:
            self.load_state_dict(keep)
        return self


class KNN:
    """Retrieval baseline: the k nearest stored episodes with the same action vote on the outcome."""

    enc = staticmethod(encode)

    def __init__(self, k: int = 5):
        self.k = k

    def fit(self, x, y, **_):
        self.x, self.y = x, (y > 0).float()
        return self

    def p_pass(self, q):
        out = torch.empty(q.shape[0])
        for i in range(0, q.shape[0], 4096):
            d = torch.cdist(q[i:i + 4096, :2 * M], self.x[:, :2 * M], p=1)
            d = d + 1e3 * (1 - q[i:i + 4096, 2 * M:] @ self.x[:, 2 * M:].T)     # same action only
            dk, idx = d.topk(min(self.k, self.x.shape[0]), largest=False)
            votes = self.y[idx] * (dk < 1e3)
            out[i:i + 4096] = (votes.sum(1) + 0.5) / ((dk < 1e3).sum(1) + 1.0)
        return out


def make(kind: str, K: int = 16, seed: int = 0):
    return KNN() if kind == "knn" else Energy(kind, K, seed)


# ---------------- world, abstracted from crypto_world (same constants, same dependency table) ----------------

def sample_world(rng: np.random.Generator, n: int, p_wrong: float, mech=None, broken=None, mechs=None):
    if mech is None:
        mech = rng.integers(M, size=n) if mechs is None else rng.choice(np.asarray(mechs), size=n)
    broken = rng.random(n) < 0.5 if broken is None else broken
    state = np.ones((n, M), dtype=bool)
    state[np.arange(n)[broken], mech[broken]] = False
    return mech, state, noisy_signal(rng, mech, p_wrong)


def noisy_signal(rng, mech, p_wrong):
    wrong = rng.random(len(mech)) < p_wrong
    return np.where(wrong, (mech + rng.integers(1, M, size=len(mech))) % M, mech)


def readings(rng, state, rho: float, abstain: float):
    """What the reader would say about each source if it loads: fixed per episode, so re-reading
    the same source repeats the same mistake."""
    r = np.where(state, 1, -1)
    r = np.where(rng.random(state.shape) < rho, -r, r)
    return np.where(rng.random(state.shape) < abstain, 0, r)


def outcome(rng, state, act):
    ok = (state | ~NEED[act]).all(1)
    return np.where(rng.random(len(act)) < np.where(ok, 1 - EPS, DELTA), 1, -1)


def training_set(rng, n: int, rho: float, p_wrong: float, abstain: float = 0.0, mechs=None):
    """Outcome-only experience under an exploring behaviour policy: (verdicts, signal, action, outcome).
    `mechs` restricts which mechanisms the events concern (one site's experience, or a held-out one)."""
    mech, state, sig = sample_world(rng, n, p_wrong, mechs=mechs)
    read = readings(rng, state, rho, abstain)
    order = np.argsort(rng.random((n, M)), axis=1)
    first = rng.random(n) < 0.7                         # usually starts at the signalled source
    for i in np.nonzero(first)[0]:
        o = order[i].tolist()
        o.remove(sig[i])
        order[i] = [sig[i]] + o
    k = rng.integers(0, 4, size=n)
    verd = np.zeros((n, M))
    for j in range(3):
        on = (k > j) & (rng.random(n) >= NOLOAD)
        idx = np.nonzero(on)[0]
        verd[idx, order[idx, j]] = read[idx, order[idx, j]]
    act = rng.choice(TRAINABLE, size=n)
    y = outcome(rng, state, act)
    T = torch.tensor
    return T(verd, dtype=torch.float32), T(sig), T(act), T(y, dtype=torch.float32)


# ---------------- decision ----------------

def utilities(model, verd: torch.Tensor, sig: torch.Tensor) -> torch.Tensor:
    """Expected utility of every action, n x A. `wait` is the known no-op (utility 0)."""
    n = verd.shape[0]
    acts = torch.tensor(TRAINABLE)
    x = model.enc(verd.repeat_interleave(len(acts), 0), sig.repeat_interleave(len(acts)), acts.repeat(n))
    p = model.p_pass(x).view(n, len(acts))
    eu = torch.zeros(n, A)
    eu[:, acts] = p + (1 - p) * FAIL - COST[acts]
    return eu


def decide(eu: torch.Tensor, barrier: float = 0.0) -> torch.Tensor:
    """Leave the default only if the best alternative beats it by more than the barrier."""
    alt = eu.clone()
    alt[:, DEFAULT] = -1e9
    best = alt.argmax(1)
    go = eu[torch.arange(len(eu)), best] - eu[:, DEFAULT] > barrier
    return torch.where(go, best, torch.full_like(best, DEFAULT))


def choose_probe(model, verd, sig, avail, barrier: float = 0.0) -> torch.Tensor:
    """The unread source whose two possible verdicts lead to different decisions and move the
    default's utility most; -1 when no source can change the decision."""
    n = verd.shape[0]
    score = torch.full((n, M), -1.0)
    for m in range(M):
        vp, vm = verd.clone(), verd.clone()
        vp[:, m], vm[:, m] = 1.0, -1.0
        ep, em = utilities(model, vp, sig), utilities(model, vm, sig)
        differs = decide(ep, barrier) != decide(em, barrier)
        score[:, m] = torch.where(differs & avail[:, m], (ep[:, DEFAULT] - em[:, DEFAULT]).abs() + 1e-6,
                                  torch.tensor(-1.0))
    best = score.argmax(1)
    return torch.where(score.max(1).values > 0, best, torch.full_like(best, -1))
