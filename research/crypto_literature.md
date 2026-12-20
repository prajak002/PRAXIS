# Crypto setting: literature and facts (2026-12-20)

Reading depth: pages fetched through a summarising tool; HTML truncated for two papers; PDFs
extracted locally with pypdf for IR 8547, M-26-15 and the OpenAI release. Everything below is
"as recorded" and must be checked against the full text before it is cited.

## Defensive agent work (the competition for Setting D)

| Work | What it tests | Feedback | Event-driven invalidation of one component? | Time horizons? |
|---|---|---|---|---|
| Can Coding Agents Migrate to PQC? (Alquwayfili, arXiv 2512.12989, ASSURE-AI 2027) | Migrate a Go RSA-2048 signer to ML-DSA-44 against a 40-check contract | Optional checker with 40 named PASS/FAIL checks; offering it did not raise completion (-2.5 pp) | No | No; only per-attempt budgets |
| PQCImplement-Bench (Saha Dip et al., arXiv 2612.03088) | Implement ML-KEM/ML-DSA/SLH-DSA patches in 9 production libraries, 15 tasks | Hidden PR tests and ACVP drivers grade the final patch | No | HNDL framing in intro only |
| LLM migration of code fragments (Pallares de Bonrostro et al., arXiv 2606.07341) | Translate pre-quantum Python snippets given the migration category; fine-tuning | Static similarity + functional pass/fail per entry | No | No |
| Chai (Villa, Kim, Chu, Shakevsky, Popa, arXiv 2606.26933) | Agentic differential testing of X.509/JWT/SAML libraries; >100 bugs, 47 libraries, 2 wolfSSL CVEs | Accept/reject verdicts across implementations; human review before disclosure | No (library ambiguities, not configuration lifecycle) | No |
| Factory migrate-post-quantum (skill, MIT, 2026) | Multi-agent crypto inventory -> CycloneDX 1.6 CBOM, severity bands, remediation plan, human gate | Schema validators (format only), lead gap pass, local tests on PRs | Partly: blast radius by key; re-audit is user-started; no event logic | Partly: data lifetimes recorded; HNDL distinguished; no Mosca |
| quantum-analyst-ai (Noblesse, 2026, academic) | Inventory, CBOM, per-asset Mosca score, migration plan, hybrid TLS demo; local LLM via MCP, closed tool lists per agent | Documented ground-truth rules; Docker lab checks | No | Mosca named as the risk score; inputs not stated in README |
| OMB M-26-15 (22 Jun 2026) | Policy: automated cryptographic inventory feeding a CBOM via SCA/SBOM, SAST/DAST, network scanners; TLS 1.3 by 2 Jan 2030 | n/a | n/a | n/a |

Gap, as recorded: none of these tests whether an agent can tell, from a notice and pass/fail
alone, which component of a working configuration the notice invalidates, in which direction,
and on what clock, and keep the rest. Factory and quantum-analyst-ai hold lifetimes and Mosca
as a calculator outside the reuse decision.

## Offensive agent work (what Setting D is not)

CryptanalysisBench (NeurIPS 2026 D&B; 191 tasks; agents submit attack scripts), KryptoPilot
(arXiv 2601.09129; CTF agent with lattice tooling), Agentic Fault Analysis (arXiv 2612.16737).
Setting D contains no attack search; its hidden state stays behind the MCP exclusion boundary.
The joint statement of 5 Dec 2026 says both labs are adding safeguards against models helping to
develop attacks on widely used cryptography; this design is consistent with that.

## Dated facts used as ground truth in `bench/items_crypto.py`

- NIST IR 8547 final (27 Oct 2026): deprecate quantum-vulnerable public-key crypto after 2030,
  disallow after 2035; federal high-value systems: PQC key establishment by 31 Dec 2030,
  signatures by 31 Dec 2031. Draft was 12 Nov 2024. (Extracted from the final PDF.)
- FIPS 203/204/205 published 13 Aug 2024 (ML-KEM, ML-DSA, SLH-DSA). SP 800-227 final Sep 2025.
- RFC 10024 (Aug 2026), formerly draft-ietf-tls-ecdhe-mlkem: X25519MLKEM768 codepoint 4588
  (recommended), SecP256r1MLKEM768 4587, SecP384r1MLKEM1024 4589. draft-ietf-tls-mlkem (pure
  ML-KEM) is in the RFC Editor queue, Informational.
- OpenSSL 3.5.0, 8 Apr 2025, LTS to 8 Apr 2030: ML-KEM, ML-DSA, SLH-DSA; default key shares
  X25519MLKEM768 and X25519. 3.0 security support ends 7 Sep 2026.
- Chrome 131 (Nov 2024) enables X25519MLKEM768 by default. Cloudflare, 28 Oct 2025: majority of
  human-initiated traffic post-quantum.
- CA/B Forum SC-081v3 (passed 11 Apr 2025): max certificate validity 200 days from 15 Mar 2026,
  100 days from 15 Mar 2027, 47 days from 15 Mar 2029.
- CVE-2022-3602/3786: OpenSSL 3.0.0-3.0.6, fixed 3.0.7. CVE-2024-3094: xz 5.6.0/5.6.1.
  KyberSlash (2024, TCHES 2025): variable-time division in several Kyber implementations, patched.
- OpenAI Ten Advances (1 Aug 2026), item 7: n^(1/400)-factor NP-hardness of approximation for
  Euclidean CVP by direct reduction from 3SAT. A hardness result; no algorithm.
- Joint OpenAI-Anthropic statement (5 Dec 2026): weaknesses in some classical internet
  cryptography found while testing unreleased models; "do not affect NIST's post-quantum
  standards"; unrelated to Anthropic's lattice papers; own migration brought forward to H1 2027,
  critical systems earlier; no algorithm named. Coalition statement of 2 Dec 2026 (Amazon,
  Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI, Oracle) backs the government call.
  The NSA release of 2 Dec 2026 could not be fetched (403).

## Not yet read in full

Factory `ALGORITHMS.md`; quantum-analyst-ai `docs/evaluation_v2.md`; Chai sections after the
first 40k characters; the two migration papers' later sections; NIST IR 8547 tables 2-5 line by
line; the Dec 2 NSA advisory.
