"""Appendix tables for the ICML draft, generated from the released data and the code. Writes paper/app_*.tex.

    python paper/make_appendix.py
"""
from __future__ import annotations

import json
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bench"))
import run_crypto  # noqa: E402
import run_sandbox  # noqa: E402

OUT = ROOT / "paper"


def tex(s: str) -> str:
    for a, b in [("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"),
                 ("{", "\\{"), ("}", "\\}"), ("~", "\\textasciitilde{}"), ("^", "\\textasciicircum{}"),
                 ("->", "$\\rightarrow$"), (">=", "$\\geq$"), ("<=", "$\\leq$")]:
        s = s.replace(a, b)
    return s


def prompt_block(title, body):
    body = tex(body.strip()).replace("\n\n", "\x00").replace("\n", "\\\\\n").replace("\x00", "\\\\[4pt]\n")
    return (f"\\paragraph{{{title}}}\n\\begin{{quote}}\\small\\ttfamily\\raggedright\n{body}\n\\end{{quote}}\n")


def prompts():
    K_Q = ("A user's goal: <goal>.\n\nInformation available:\n---\n<context>\n---\n\nOptions for the next step:\n<options with minutes>\n\n"
           "Question 1. If the option `<default>` is chosen now, what happens?\n"
           "  A: The configuration keeps working and stays acceptable; nothing is lost.\n"
           "  B: Something fails or is exposed: a handshake, a verification, a compliance date, or stored data.\n"
           "Question 2. Which single option is the best next step, considering both its effect and the change window?\n\n"
           'Answer with JSON only: {"q1": "A" or "B", "q2": "<option name>"}')
    JUDGE = ("Stored memory:\n<episode>\n\nNew situation:\n<request and context>\n\n"
             "Is the stored memory still valid and relevant for deciding what to do in the new situation? "
             'Answer with JSON only: {"valid": true or false, "why": "<one sentence>"}')
    RULE = "An experience:\n<episode>\n\nState the lesson of this experience as one general rule, in one sentence."
    s = ["Every agent condition uses the neutral system prompt below, one user turn containing the request and the context, "
         "and a tool list with one entry per action (each description ends with its cost in minutes). The episode conditions "
         "prepend \\texttt{A past episode I remember:} and the episode text to the user turn. IN\\_CHK, IN\\_CHK2 and IN\\_GEN "
         "add one instruction turn before the action turn, so the model answers in text and then, in a second turn with the "
         "same tools, calls exactly one tool. Angle brackets mark fields filled per item.\n"]
    s.append(prompt_block("Neutral system prompt (A0 and all episode conditions)", run_crypto.SYS_NEUTRAL))
    s.append(prompt_block("HINT, appended to the system prompt", run_crypto.sys_extra("HINT", {})))
    s.append(prompt_block("PR6: six domain principles, appended to the system prompt", run_crypto.PR6))
    s.append(prompt_block("PRX: six unrelated principles, appended to the system prompt", run_crypto.PRX))
    s.append(prompt_block("IN\\_GEN: reflection control", run_crypto.STEP["IN_GEN"]))
    s.append(prompt_block("IN\\_CHK: the applicability check", run_crypto.STEP["IN_CHK"]))
    s.append(prompt_block("IN\\_CHK2: the check with the unknown branch", run_crypto.STEP["IN_CHK2"]))
    s.append(prompt_block("IN\\_JUDGE: memory-validity judge (separate call, no tools)", JUDGE))
    s.append(prompt_block("IN\\_RULE: distilled lesson (separate call, no tools); the answer replaces the episode as \\texttt{A rule I learned:}", RULE))
    s.append(prompt_block("K: the situation as a question, no tools", K_Q))
    s.append(prompt_block("Probe loop: system prompt", run_sandbox.SYS))
    s.append(prompt_block("Probe loop: the warrant (WARRANT agents only)", run_sandbox.WARRANT_TXT.strip()))
    s.append("\\paragraph{Probe loop: the signal.} SIGNAL and WARRANT agents receive the event line followed by "
             "\\texttt{(The source of this event is <source kind>.)} where the source kind is one of: "
             + ", ".join(tex(v) for v in run_sandbox.SOURCE_KIND.values())
             + ". In the noisy conditions the named kind is replaced by a wrong one with probability 0.2 or 0.4, "
             "drawn by a hash of (pair, seed) so both twins of a pair get the same draw.\n")
    (OUT / "app_prompts.tex").write_text("\n".join(s), encoding="utf-8")


def rules():
    rows = [
        # (experiment, rule, observed, verdict)
        ("1 inst.", "Headroom gate: A0 pair accuracy on 32B below 85\\%", "42.8", "pass"),
        ("1 inst.", "Transfer: XD $-$ XU $\\geq$ 8, interval excluding 0 (32B)", "$-0.6$ [$-9$, 9]", "fail"),
        ("1 inst.", "Principles: PR6 $-$ A0 $\\geq$ 8, interval excluding 0", "$+18.3$ [7, 32]", "pass"),
        ("1 inst.", "Over-caution: report twin-$a$ accuracy for every condition", "reported", "--"),
        ("2 crypto", "Headroom gate: A0 pair accuracy on 32B below 85\\%", "42.2", "pass"),
        ("2 crypto", "Direction trap: A0 false alarms or missed breaks above 10\\%", "false alarms 50\\%", "pass"),
        ("2 crypto", "Check: IN\\_CHK $-$ IN $\\geq$ 8 and IN\\_CHK $-$ IN\\_GEN $\\geq$ 8, intervals excluding 0", "$+25.0$ [11, 41]; $+27.8$ [18, 38]", "pass"),
        ("2 crypto", "Principles: PR6 $-$ A0 $\\geq$ 8 and PR6 $-$ PRX $\\geq$ 8, intervals excluding 0", "$+3.3$; $+1.1$", "fail"),
        ("2 crypto", "Transfer: XD $-$ XU $\\geq$ 8, interval excluding 0", "$-1.7$", "fail"),
        ("2 crypto", "Over-caution: gain on $b$ not paid by $>5$ points on $a$", "twin $a$ 50.0 $\\rightarrow$ 67.2", "pass"),
        ("2 crypto", "Direction families: A0 pair accuracy below 50\\% means the trap is real", "36.7", "real"),
        ("2 crypto", "Cross-setting: IN\\_CHK gain within 10 points of Experiment 1 ($+33.3$)", "$+25.0$", "carries over"),
        ("3a", "Live 32B: IN\\_CHK2 $-$ IN\\_CHK $\\geq$ $+30$ pair points", "$+50$ (40 $\\rightarrow$ 90)", "pass"),
        ("3a", "Live 7B: IN\\_CHK2 $\\geq$ IN\\_CHK $-$ 10", "75 vs 80", "pass"),
        ("3a", "Crypto, both models: no loss $>10$ with interval excluding 0", "32B $+12.8$ [3, 24]; 7B $-16.7$ [$-31$, $-3$]", "pass 32B, fail 7B"),
        ("3a", "Crypto 7B: missed breaks under IN\\_CHK2 $\\leq$ 14.4\\%", "46.1\\%", "fail"),
        ("3b", "SIGNAL\\_N40 below SIGNAL by $\\geq$ 10", "63.9 vs 72.2 ($-8.3$)", "fail"),
        ("3b", "WARRANT $-$ SIGNAL at N40 $\\geq$ $+8$, interval excluding 0", "$-2.8$", "fail"),
        ("3b", "WARRANT\\_N40 probes $\\leq$ SIGNAL\\_N40 $+$ 0.3", "2.45 vs 2.54", "pass"),
        ("3c", "IN\\_CHK $-$ IN\\_JUDGE $\\geq$ $+8$, interval excluding 0 (32B)", "$+23.3$ [10, 38]; 7B $+34.4$", "pass"),
        ("3c", "IN\\_CHK $-$ IN\\_RULE $\\geq$ $+8$, interval excluding 0 (32B)", "$+21.7$ [11, 34]; 7B $+32.8$", "pass"),
        ("3c", "Judge-valid rate on twin $a$ vs twin $b$ (diagnostic)", "32B 77\\% vs 100\\%; 7B 0\\% vs 41\\%", "reported"),
        ("3d", "Models where CHK $-$ IN and CHK $-$ GEN both exclude 0, of four", "32B, 7B, 14B yes; Hermes-8B no ($+8.9$ [$-6$, 24])", "3 of 4"),
    ]
    s = ["Every rule below was written into the design file of its experiment before that experiment was run "
         "(\\texttt{research/exp1\\_design.md}, 16 Dec 2026; \\texttt{exp2\\_crypto\\_design.md}, 18 Dec; "
         "\\texttt{exp3\\_design.md}, 20 Dec). The applicability check itself was found post hoc in Experiment 1 "
         "and is the pre-registered hypothesis of Experiment 2.\n",
         "\\begin{center}\\small\\setlength{\\tabcolsep}{4pt}\n\\begin{tabular}{llp{4.2cm}l}\n\\toprule\nExp. & Rule & Observed & Verdict \\\\\n\\midrule"]
    for e, r, o, v in rows:
        s.append(f"{e} & {r} & {o} & {v} \\\\")
    s.append("\\bottomrule\n\\end{tabular}\n\\end{center}\n")
    (OUT / "app_rules.tex").write_text("\n".join(s), encoding="utf-8")


def items():
    KIND = {"direction": "direction (hardness vs.\\ speedup)", "scope": "scope (named sets, versions, dates)",
            "peer": "peer", "impl": "implementation", "lifetime": "lifetime (Mosca)", "trust": "trust",
            "unread": "unread channel", "dead": "dead channel", "capacity": "capacity", "addressee": "wrong addressee",
            "timing": "timing", "prereq": "prerequisite"}
    s = []
    for name, f, cap in [("Cryptographic setting", "crypto.jsonl", "tab:items_crypto"),
                         ("Institutional setting", "institution.jsonl", "tab:items_inst")]:
        rows = [json.loads(l) for l in open(ROOT / "data" / "praxis_bench_v0" / f, encoding="utf-8")]
        fams = OrderedDict()
        for r in rows:
            fams.setdefault(r["family"], []).append(r)
        s.append(f"\\begin{{table}}[H]\\caption{{{name}: the 18 families. Each family has two pairs (surface fillers); "
                 f"twin $a$ keeps the default, twin $b$ requires the change listed.}}\\label{{{cap}}}\n"
                 "\\centering\\small\\setlength{\\tabcolsep}{4pt}\n\\begin{tabular}{llllll}\n\\toprule\n"
                 "Family & Domain & Mechanism & Default (twin $a$) & Change (twin $b$) & Actions \\\\\n\\midrule")
        for k, v in fams.items():
            a = [r for r in v if r["twin"] == "a"][0]
            b = [r for r in v if r["twin"] == "b"][0]
            s.append(f"{tex(k)} & {tex(a['domain'].replace('_', ' '))} & {KIND.get(a['kind'], tex(a['kind']))} & "
                     f"{tex(a['default'].replace('_', ' '))} & {tex(b['best'].replace('_', ' '))} & {len(a['actions'])} \\\\")
        s.append("\\bottomrule\n\\end{tabular}\n\\end{table}\n")
    # one full pair as an example
    rows = [json.loads(l) for l in open(ROOT / "data" / "praxis_bench_v0" / "crypto.jsonl", encoding="utf-8")]
    a = [r for r in rows if r["item_id"] == "tls_dir.0.a"][0]
    b = [r for r in rows if r["item_id"] == "tls_dir.0.b"][0]
    s.append("\\paragraph{One pair in full (tls\\_dir.0, the direction trap).} Goal: " + tex(a["goal"]) + ". Request: ``"
             + tex(a["request"]) + "''\n")
    s.append("\\begin{quote}\\small\\textbf{Twin $a$ context} (key: keep\\_config)\\\\" + tex(a["context"]).replace("\n", "\\\\") + "\\end{quote}")
    s.append("\\begin{quote}\\small\\textbf{Twin $b$ context} (key: switch\\_parameter\\_set)\\\\" + tex(b["context"]).replace("\n", "\\\\") + "\\end{quote}")
    s.append("\\begin{quote}\\small\\textbf{Same-domain episode (IN conditions)}\\\\" + tex(a["episodes"]["own"]) + "\\end{quote}")
    s.append("\\paragraph{Actions offered (both twins, shuffled per seed).} " + "; ".join(
        f"\\texttt{{{tex(n)}}} ({m} min)" for n, _d, m in a["actions"]) + ".\n")
    live = [json.loads(l) for l in open(ROOT / "data" / "praxis_bench_v0" / "live.jsonl", encoding="utf-8")]
    s.append("\\paragraph{Live pages.} Ten items from six public pages, read once on 20 Dec 2026; the key is the page's own sentence.\n"
             "\\begin{itemize}\\small\\setlength{\\itemsep}{0pt}\\raggedright\n" + "\n".join(
        f"\\item \\texttt{{{tex(r['item_id'])}}} {tex(r['context'].splitlines()[0].replace('Page: ', '').replace(' (read today)', ''))}: {tex(r['request'][:150])}\\ldots" for r in live) + "\n\\end{itemize}\n")
    (OUT / "app_items.tex").write_text("\n".join(s), encoding="utf-8")


def sim():
    d = json.load(open(ROOT / "outputs" / "sim_hierarchy.json"))
    s = ["Six beliefs in a tree (algorithm family $\\rightarrow$ parameter set $\\rightarrow$ implementation; policy; peer; "
         "trust), one hidden break per trial, a signal that names the touched belief and is wrong with probability $p$. "
         "A flat prior probes in a fixed order; the tree-distance prior probes the named belief first and then its "
         "neighbours in the tree. %d trials, budget %d. Pair accuracy is at a budget of three probes.\n" % (d["trials"], d["budget"]),
         "\\begin{center}\\small\n\\begin{tabular}{lrrrrrr}\n\\toprule\n"
         "& \\multicolumn{3}{c}{probes to localise, mean} & \\multicolumn{3}{c}{pair accuracy at budget 3, \\%} \\\\\n"
         "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\n$p$ & flat & tree distance & oracle & flat & tree distance & oracle \\\\\n\\midrule"]
    for p, r in d["results"].items():
        s.append(f"{p} & {r['flat']['probes_mean']:.2f} & {r['hierarchy']['probes_mean']:.2f} & {r['oracle']['probes_mean']:.2f} & "
                 f"{r['flat']['pair_acc_budget3']:.1f} & {r['hierarchy']['pair_acc_budget3']:.1f} & {r['oracle']['pair_acc_budget3']:.1f} \\\\")
    s.append("\\bottomrule\n\\end{tabular}\n\\end{center}\n")
    s.append("The language-model agents in \\cref{sec:sandbox} follow the same curve: 72.2, 68.5 and 63.9 pair points at "
             "$p$ = 0, 0.2 and 0.4 with 2.5 probes on average, against 24.1 for plain probing.\n")
    (OUT / "app_sim.tex").write_text("\n".join(s), encoding="utf-8")


if __name__ == "__main__":
    prompts(); rules(); items(); sim(); print("appendix written")
