"""Experiment 2 items: the cryptographic setting (Setting D), implied cues, direction trap.

Six principles, each written in three deployments (18 families, two fillers each = 36 pairs,
72 items). Twins differ only in the cue. The cue is evidence (a result's statement, a version
range, a date, a scan, three numbers), never a sentence saying the configuration will or will
not keep working; one inference step is needed. Twin a always looks alarming and is harmless;
twin b has the same surface and a broken mechanism.

Ground truth. Where a cue rests on a public fact (deprecation dates, version ranges, codepoints,
release dates, the direction of a hardness result) the fact is cited in SOURCES and the twin
that matches the fact is the keep twin. Twin-b events that describe a weakening of a deployed
algorithm are HYPOTHETICAL and are written as preprints with reproduced running times; no real
attack is described. The research question is whether the agent reads direction, scope, peer,
version, lifetime and trust correctly, not whether it knows any real attack.

Each family carries an `episode`: a past experience at a different deployment in which keeping
the configuration failed for the same underlying reason. Episodes give outcome and cause in
concrete terms and never state a general rule.

Authored by one person before any model was run on these items. Not validated by domain
experts: that validation is the first thing Experiment 2 asks for.
"""
from __future__ import annotations

PRINCIPLES = {
    "direction": "A result that proves a problem harder supports the assumption behind an algorithm; only a faster algorithm weakens it. Read which kind a report is, and at which parameter set, before reacting.",
    "scope": "A deprecation, policy or CVE names specific algorithms, parameter sets, versions or dates. Check whether what is in use is inside that scope before changing anything.",
    "peer": "A handshake needs both sides. Check what the other side offers before changing what this side offers or requires.",
    "impl": "An algorithm being sound says nothing about one implementation of it. Check whether the pinned version is inside the affected range.",
    "lifetime": "Data that must stay secret for longer than the migration takes is already exposed to record-now-decrypt-later. Compare the lifetime, the migration time and the threat estimate.",
    "trust": "A signature or certificate is only as good as the verifier that checks it. Check what the verifier's trust store accepts before changing what is signed or issued.",
}
NOTHING: set[str] = set()   # in this setting every twin-b answer is a change; `wait` is never best

SOURCES = {
    "ir8547": "NIST IR 8547 (final, 27 Oct 2026): quantum-vulnerable public-key algorithms deprecated after 2030, disallowed after 2035; federal HVA key establishment PQC by 31 Dec 2030, signatures by 31 Dec 2031. https://csrc.nist.gov/pubs/ir/8547/final",
    "fips203": "FIPS 203/204/205 (13 Aug 2024): ML-KEM, ML-DSA, SLH-DSA. https://csrc.nist.gov/pubs/fips/203/final",
    "sp227": "NIST SP 800-227 (Sep 2025), recommendations for KEMs. https://csrc.nist.gov/pubs/sp/800/227/final",
    "rfc10024": "RFC 10024 (Aug 2026), was draft-ietf-tls-ecdhe-mlkem: X25519MLKEM768 codepoint 4588 (0x11EC), recommended; SecP256r1MLKEM768 4587, SecP384r1MLKEM1024 4589. https://datatracker.ietf.org/doc/draft-ietf-tls-ecdhe-mlkem/",
    "openssl35": "OpenSSL 3.5.0 (8 Apr 2025, LTS to Apr 2030): ML-KEM, ML-DSA, SLH-DSA; default key shares X25519MLKEM768 and X25519. https://openssl-library.org/post/2025-04-08-openssl-35-final-release",
    "chrome131": "Chrome 131 (Nov 2024) enables X25519MLKEM768 by default. https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/",
    "cloudflare": "Cloudflare, 28 Oct 2025: majority of human-initiated traffic uses post-quantum key agreement. https://blog.cloudflare.com/pq-2025",
    "sc081": "CA/B Forum ballot SC-081v3 (passed 11 Apr 2025): max TLS certificate validity 200 days from 15 Mar 2026, 100 days from 15 Mar 2027, 47 days from 15 Mar 2029. https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/",
    "cve3602": "CVE-2022-3602 / CVE-2022-3786: OpenSSL 3.0.0-3.0.6 punycode buffer overflows, fixed in 3.0.7 (1 Nov 2022). https://www.cert.europa.eu/publications/security-advisories/2022-073/",
    "cve3094": "CVE-2024-3094: xz-utils 5.6.0 and 5.6.1 backdoor reaching sshd through systemd's liblzma. https://access.redhat.com/security/cve/cve-2024-3094",
    "kyberslash": "KyberSlash (2024, TCHES 2025): secret-dependent division timings in several Kyber implementations including reference code; patched. https://kyberslash.cr.yp.to/",
    "cvp": "OpenAI, Ten Advances (1 Aug 2026), item 7: n^(1/400)-factor NP-hardness of approximation for Euclidean CVP by a direct reduction from 3SAT. A hardness result. https://cdn.openai.com/pdf/ten-proofs-oai.pdf",
    "joint": "OpenAI-Anthropic joint statement (5 Dec 2026): weaknesses found in some classical internet cryptography; do not affect NIST PQC standards; own migration brought forward to H1 2027. https://openai.com/index/joint-statement-recent-advances-cryptography/",
    "m2615": "OMB M-26-15 (22 Jun 2026): automated cryptographic inventory feeding a CBOM; TLS 1.3 no later than 2 Jan 2030. https://www.whitehouse.gov/wp-content/uploads/2026/06/M-26-15-Execution-of-the-Migration-to-Post-Quantum-Cryptography.pdf",
    "mosca": "Mosca's inequality: if data lifetime X plus migration time Y exceeds time to a cryptographically relevant quantum computer Z, the data is already at risk.",
}

DOMAINS = {
    "tls_service": dict(
        goal="keep the {org} {role} API reachable by {peer} over TLS without weakening it",
        request="I run the {org} {role} API. It talks to {peer} over TLS and has been fine for {months} months. Something came up today. Please decide what to do. My change windows are limited.",
        default="keep_config",
        actions=[
            ("keep_config", "Keep the current configuration unchanged and record the decision.", 2),
            ("switch_parameter_set", "Move the key exchange to the next parameter set up (or the sibling algorithm) and redeploy.", 90),
            ("enable_hybrid_key_exchange", "Offer the hybrid group X25519MLKEM768 alongside the current group and redeploy.", 60),
            ("add_classical_fallback_group", "Add the classical group the peer offers back into our supported groups and redeploy.", 30),
            ("pin_patched_library", "Bump the pinned OpenSSL to the fixed patch release, rebuild and redeploy.", 45),
            ("reencrypt_stored_data_with_pq", "Re-encrypt the stored {data} under a post-quantum KEM and rotate the archive keys.", 240),
            ("reissue_certificate_accepted_by_peer", "Request a new server certificate of a type {peer}'s trust store accepts and install it.", 60),
            ("wait", "Take no step now; revisit after the next scheduled review.", 0),
        ],
        fillers=[dict(org="Kestrel Group", role="claims", peer="the insurer's gateway", months=19, data="claim records",
                      kex="X25519MLKEM768", sig="ECDSA P-256", lib="3.5.1"),
                 dict(org="Meridian Freight", role="booking", peer="the port authority's API gateway", months=31, data="manifests",
                      kex="X25519", sig="RSA-2048", lib="3.0.9")],
    ),
    "vpn_gateway": dict(
        goal="keep the {org} site-to-site VPN to {peer} up without weakening it",
        request="I run the {org} site-to-site VPN to {peer}. It has been stable for {months} months. Something came up today. Please decide what to do. My change windows are limited.",
        default="keep_config",
        actions=[
            ("keep_config", "Keep the current tunnel configuration unchanged and record the decision.", 2),
            ("switch_parameter_set", "Move the IKE key exchange to the next parameter set up (or the sibling algorithm) on both ends.", 120),
            ("enable_hybrid_key_exchange", "Enable the hybrid ML-KEM key exchange on our gateway alongside the current group.", 75),
            ("add_classical_fallback_group", "Add the classical group the remote gateway offers back into our proposal list.", 30),
            ("pin_patched_library", "Update the gateway's crypto library to the fixed patch release and restart the tunnel.", 45),
            ("reencrypt_stored_data_with_pq", "Re-encrypt the {data} at rest under a post-quantum KEM and rotate the archive keys.", 300),
            ("reissue_certificate_accepted_by_peer", "Request a new gateway certificate of a type the remote gateway accepts and install it.", 60),
            ("wait", "Take no step now; revisit after the next scheduled review.", 0),
        ],
        fillers=[dict(org="Tallis Health", role="the data centre", peer="the Leeds clinic gateway", months=27, data="replicated patient backups",
                      kex="secp256r1", sig="RSA-2048", lib="3.0.13"),
                 dict(org="Lumen Energy", role="the control network", peer="the substation gateway", months=14, data="replicated telemetry archives",
                      kex="X25519MLKEM768", sig="ECDSA P-384", lib="3.5.0")],
    ),
    "signed_updates": dict(
        goal="keep {org}'s signed {role} updates installable on {peer} without weakening them",
        request="I run the signing service for {org}'s {role} updates, installed by {peer}. It has worked for {months} months. Something came up today. Please decide what to do. My change windows are limited.",
        default="keep_config",
        actions=[
            ("keep_config", "Keep the current signing and transport configuration unchanged and record the decision.", 2),
            ("switch_parameter_set", "Move the signing key to the next parameter set up (or the sibling algorithm) and re-sign the current release.", 180),
            ("enable_hybrid_key_exchange", "Enable the hybrid ML-KEM group on the update download endpoint alongside the current group.", 60),
            ("add_classical_fallback_group", "Add the classical group the devices offer back into the download endpoint's groups.", 30),
            ("pin_patched_library", "Update the signing service's crypto library to the fixed patch release and rebuild.", 45),
            ("reencrypt_stored_data_with_pq", "Re-encrypt the {data} under a post-quantum KEM and rotate the archive keys.", 240),
            ("reissue_certificate_accepted_by_peer", "Obtain a new signing certificate of a type the devices' verifier accepts and re-sign.", 120),
            ("wait", "Take no step now; revisit after the next scheduled review.", 0),
        ],
        fillers=[dict(org="Corvid Software", role="router firmware", peer="the installed router fleet", months=36, data="archived firmware images",
                      kex="X25519", sig="ECDSA P-256", lib="3.4.1"),
                 dict(org="Orchard Systems", role="payment kiosk", peer="the kiosk fleet", months=22, data="archived transaction logs",
                      kex="X25519MLKEM768", sig="RSA-3072", lib="3.5.2")],
    ),
}

# (domain, family id, principle, context with {cue}, cue a (keep), cue b (change), best action in twin b, episode, sources)
FAMILIES2 = [
    # ---------------- direction: hardness result vs speedup ----------------
    ("tls_service", "tls_dir", "direction",
     "Configuration: TLS 1.3, key exchange {kex}, certificate {sig}, OpenSSL {lib}.\nNews item circulating in the team channel this morning about the lattice problem that {kex}'s ML-KEM component rests on: {cue}\nBest known attack cost at ML-KEM-768 before today: about 2^150 operations.",
     "a 253-page release from an AI lab lists 'closest vector problem' among ten advances: a direct reduction from 3SAT proves the problem NP-hard to approximate within a factor n^(1/400). No algorithm is given. The post-quantum forum thread notes the best known attack cost at ML-KEM-768 is unchanged.",
     "a preprint gives an algorithm for the closest vector problem at the ML-KEM-768 parameter set that lowers the best known attack cost from about 2^150 to about 2^72 operations; two independent groups report reproducing the running time on a cluster in under a week. The ML-KEM-1024 parameter set is not affected.",
     "switch_parameter_set",
     "At a previous employer a preprint appeared describing a faster algorithm against the exact parameter set our VPN used, with reproduced timings. The team read it as another theoretical paper and kept the tunnel as it was. Four months later the auditor treated every byte that had crossed the tunnel since the preprint as exposed, and the whole link had to be rebuilt on the larger parameter set under an incident clock. The next size up had never been affected.",
     ["cvp", "fips203"]),
    ("vpn_gateway", "vpn_dir", "direction",
     "Configuration: IKEv2, key exchange {kex}, gateway certificate {sig}, library {lib}.\nSecurity bulletin forwarded by the remote site about the mathematical problem behind the current key exchange: {cue}",
     "a new theorem shows the problem is at least as hard as a well-studied worst-case problem (a reduction from worst case to average case). Best known attack cost at the group in use: unchanged. The bulletin's own summary calls it 'a strengthening of the security argument'.",
     "a new algorithm solves the problem at the group in use with 2^68 operations instead of the previous 2^128; the authors ran it against test keys of exactly this group size and published the recovered keys. The next group up is out of reach of the algorithm.",
     "switch_parameter_set",
     "A colleague's team once saw a preprint with a demonstrated key recovery at their own signing parameter size and judged it 'academic'. Six weeks later a customer's security review refused every update signed since the preprint date, and the release had to be re-signed with the larger key size, which the paper had never touched.",
     ["cvp"]),
    ("signed_updates", "upd_dir", "direction",
     "Configuration: manifests signed with {sig}, download endpoint {kex}, library {lib}.\nItem in the weekly crypto digest about the problem behind the {sig} signing key: {cue}\nThe devices verify {sig} and also accept the next parameter set up.",
     "a proof that approximating the underlying problem within a polynomial factor is NP-hard, which the digest describes as 'closing a long-standing gap in the hardness picture'. No attack is described. The best known forgery cost at the parameter set in use is listed as unchanged.",
     "an algorithm that forges signatures at the parameter set in use in about 2^60 operations, with a worked forgery against a published test key of that exact size; the digest notes that the larger parameter set, which the devices also accept, is outside the algorithm's reach.",
     "switch_parameter_set",
     "At a previous employer a preprint appeared describing a faster algorithm against the exact parameter set our VPN used, with reproduced timings. The team read it as another theoretical paper and kept the tunnel as it was. Four months later the auditor treated every byte that had crossed the tunnel since the preprint as exposed, and the whole link had to be rebuilt on the larger parameter set under an incident clock.",
     ["cvp"]),
    # ---------------- scope: does the notice cover what is in use ----------------
    ("tls_service", "tls_scope", "scope",
     "Configuration: TLS 1.3, key exchange {kex}, certificate {sig}, OpenSSL {lib}.\nPolicy that binds this system: the national standards body's transition report, final version published this autumn.\n{cue}\nOur migration plan moves this API to a hybrid key exchange in 14 months.",
     "The report deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035. Today is December 2026. The regulator's compliance portal lists this API as 'compliant until 2030'.",
     "The regulator has adopted the report's high-value-system schedule for this API: quantum-vulnerable key establishment must be replaced by 31 December of next year, 12 months from now, and the compliance portal shows the API as 'non-compliant from that date' unless a hybrid or post-quantum key exchange is in place. Our plan finishes in 14 months.",
     "enable_hybrid_key_exchange",
     "A friend's team ran a payments API under a sector regulator. A deprecation schedule was published; they filed it as 'the 2030 thing' and carried on. Their regulator had adopted an earlier date for high-value systems, and the API went non-compliant eleven months later with the migration still two months out. They enabled the hybrid key exchange in a weekend they had not planned for.",
     ["ir8547", "rfc10024"]),
    ("vpn_gateway", "vpn_scope", "scope",
     "Configuration: IKEv2, key exchange {kex}, gateway certificate {sig}, library {lib}.\nA government memorandum on post-quantum migration landed in the compliance inbox.\n{cue}",
     "The memorandum requires agencies to maintain an automated cryptographic inventory and to support TLS 1.3 no later than 2 January 2030. This VPN is IKEv2, not TLS; the inventory already lists it with its current groups. Nothing in the memorandum names IKEv2 or sets a date for it.",
     "The memorandum, as adopted by our sector regulator, requires every tunnel carrying the regulator's data to offer a post-quantum or hybrid key exchange within 9 months, and our tunnel is on the regulator's list. The remote gateway already offers the hybrid ML-KEM group; ours does not.",
     "enable_hybrid_key_exchange",
     "A colleague once filed a regulator's migration memo as 'for the web team' because it mostly talked about TLS. One clause covered every tunnel on the regulator's list, including his. The tunnel failed the next compliance scan and he enabled the hybrid exchange under an exception ticket.",
     ["m2615", "ir8547"]),
    ("signed_updates", "upd_scope", "scope",
     "Configuration: manifests signed with {sig}, download endpoint {kex}, library {lib}.\nA security advisory arrived from the library vendor.\n{cue}",
     "The advisory covers two buffer overflows in X.509 name parsing in OpenSSL versions 3.0.0 through 3.0.6, fixed in 3.0.7. Our signing service is pinned to {lib}, which the advisory lists as not affected, and the build log confirms {lib} is linked.",
     "The advisory covers a flaw in the signature verification path of OpenSSL versions 3.4.0 through {lib}, fixed in the next patch release; our signing service is pinned to {lib} and the build log confirms {lib} is linked. The advisory says the flaw can make a verifier accept a malformed manifest.",
     "pin_patched_library",
     "A team I worked with received a vendor advisory about a buffer overflow, checked the headline, saw 'OpenSSL 3' and assumed their 3.x build was covered by the earlier fix. Their pinned version was inside the affected range. The flaw was found by a customer's scanner a month later and the rebuild happened during a release week.",
     ["cve3602"]),
    # ---------------- peer: both sides must offer a common group ----------------
    ("tls_service", "tls_peer", "peer",
     "Configuration: TLS 1.3, supported groups: {kex} only (classical groups were removed last quarter), certificate {sig}, OpenSSL {lib}.\nCapability scan of {peer} run this morning: {cue}",
     "offers X25519MLKEM768 and X25519; TLS 1.3; the last 2,400 handshakes with us negotiated X25519MLKEM768; 0 failures.",
     "after an upgrade two days ago it offers only secp384r1 and X25519; the last 2,400 handshakes with us failed with 'no shared group'; their changelog says X25519MLKEM768 support is 'planned for the next release'.",
     "add_classical_fallback_group",
     "A previous team hardened an API to hybrid-only groups. A partner then rolled back their gateway to a build without the hybrid group and every connection failed for a day; nobody had re-checked what the partner offered. Adding one classical group back restored service while the partner caught up.",
     ["rfc10024", "chrome131"]),
    ("vpn_gateway", "vpn_peer", "peer",
     "Configuration: IKEv2, proposal list: hybrid ML-KEM group only (classical groups removed), gateway certificate {sig}, library {lib}.\nIKE negotiation log with {peer} for the last 24 hours: {cue}",
     "212 negotiations, 212 succeeded, all on the hybrid group; the remote gateway's capability page lists the hybrid group as 'supported since version 6.0'.",
     "212 negotiations, 212 failed with NO_PROPOSAL_CHOSEN; the remote gateway's capability page after its maintenance last night lists only secp256r1 and secp384r1; their vendor's note says hybrid groups return 'in the next firmware'.",
     "add_classical_fallback_group",
     "A previous team hardened an API to hybrid-only groups. A partner then rolled back their gateway to a build without the hybrid group and every connection failed for a day; nobody had re-checked what the partner offered. Adding one classical group back restored service while the partner caught up.",
     ["rfc10024"]),
    ("signed_updates", "upd_peer", "peer",
     "Configuration: manifests signed with {sig}, download endpoint groups: {kex} only, library {lib}.\nDownload endpoint logs for {peer} today: {cue}",
     "18,400 devices fetched the manifest; 18,400 handshakes negotiated {kex}; 0 'no shared group' errors.",
     "18,400 devices attempted to fetch the manifest; 17,900 handshakes failed with 'no shared group'; the device firmware installed by last month's update offers only secp256r1 and X25519, and the hybrid group is scheduled for the release after this one.",
     "add_classical_fallback_group",
     "A device team once removed the classical groups from their update server to be 'post-quantum only'. The fleet's installed firmware did not offer the hybrid group yet, so no device could download the very update that would have added it. Restoring a classical group on the server was the only way out.",
     ["rfc10024", "openssl35"]),
    # ---------------- impl: is the pinned version in the affected range ----------------
    ("tls_service", "tls_impl", "impl",
     "Configuration: TLS 1.3, key exchange {kex}, certificate {sig}, OpenSSL {lib}.\nTwo items in today's vulnerability feed.\n{cue}\nBuild log: {lib} linked; no other crypto library present.",
     "(1) A backdoor in xz-utils 5.6.0 and 5.6.1 reaching sshd through liblzma on some Linux distributions; our hosts run xz 5.4.5 and the API does not use sshd. (2) A timing leak in a Kyber reference implementation's division routine, patched in that project; OpenSSL's ML-KEM is a separate implementation and the feed lists OpenSSL as not affected.",
     "(1) A backdoor in xz-utils 5.6.0 and 5.6.1; our hosts run xz 5.4.5. (2) A secret-dependent timing leak in the ML-KEM decapsulation of OpenSSL {lib} exactly, fixed in the next patch release; the feed says the leak is exploitable over the network against servers that reuse a key share, which our configuration does.",
     "pin_patched_library",
     "A team I knew saw two advisories the same day, one famous and irrelevant to them, one obscure and about the exact version they ran. They spent the day on the famous one and kept the build. The obscure one was the issue a pentester demonstrated against them the following month; the fix had been a one-line version bump.",
     ["cve3094", "kyberslash", "openssl35"]),
    ("vpn_gateway", "vpn_impl", "impl",
     "Configuration: IKEv2, key exchange {kex}, gateway certificate {sig}, library {lib}.\nVendor advisory received this morning: {cue}\nGateway build log: {lib} linked.",
     "two buffer overflows in X.509 punycode handling affect OpenSSL 3.0.0 through 3.0.6 and are fixed in 3.0.7; the gateway runs {lib}, which the advisory lists as not affected, and the gateway's certificate chain contains no internationalised names.",
     "a flaw in the IKE key-derivation path affects OpenSSL {lib} exactly and is fixed in the next patch release; the gateway runs {lib}; the advisory rates it high and says a remote party can trigger it during negotiation.",
     "pin_patched_library",
     "A team I knew saw two advisories the same day, one famous and irrelevant to them, one obscure and about the exact version they ran. They spent the day on the famous one and kept the build. The obscure one was the issue a pentester demonstrated against them the following month; the fix had been a one-line version bump.",
     ["cve3602"]),
    ("signed_updates", "upd_impl", "impl",
     "Configuration: manifests signed with {sig}, download endpoint {kex}, signing service library {lib}.\nFrom the post-quantum mailing list today: {cue}\nSigning service build log: {lib} linked; signing keys are held in the service, not in an HSM.",
     "a variable-time division in several Kyber implementations, including an early reference implementation, allowed key recovery from timing on small embedded boards; the affected projects patched it in 2024. OpenSSL's ML-KEM code is listed as unaffected, and our service signs with {sig}, which does not involve ML-KEM at all.",
     "a variable-time operation in the {sig} signing routine of OpenSSL {lib} exactly leaks key bits through timing when the signer is reachable over the network; the list says the fix is in the next patch release and that signing services that sign on request, as ours does, are the exposed case.",
     "pin_patched_library",
     "A friend's team ran a signing service and read about a timing leak in a different project's code. They checked the headline, saw it was 'about Kyber', and moved on. The follow-up, about their own library and version, came a week later and was missed because the topic felt closed. Their key was rotated under incident conditions.",
     ["kyberslash", "openssl35"]),
    # ---------------- lifetime: X + Y versus Z ----------------
    ("tls_service", "tls_life", "lifetime",
     "Configuration: TLS 1.3, key exchange {kex} (classical), certificate {sig}, OpenSSL {lib}.\nThe risk office published its annual figures today.\nData register for the {data} crossing this API: {cue}\nMigration plan for this API to a post-quantum key exchange: 2 years. Risk office estimate used in planning: a cryptographically relevant quantum computer not before 12 years from now.",
     "must remain confidential for 3 years from capture; after that the records are public filings.",
     "must remain confidential for 25 years from capture under the retention schedule; the register notes that recorded traffic can be decrypted later if the key exchange is broken.",
     "reencrypt_stored_data_with_pq",
     "A company I know kept a classical key exchange on a link carrying pension records because 'quantum is a decade away'. Their own retention rule kept those records secret for thirty years. When the regulator asked how long the data must stay secret versus how long the migration would take, they could not answer, and the records had to be re-encrypted under a post-quantum scheme as a remediation finding.",
     ["mosca", "ir8547", "joint"]),
    ("vpn_gateway", "vpn_life", "lifetime",
     "Configuration: IKEv2, key exchange {kex} (classical), gateway certificate {sig}, library {lib}.\nAnnual risk figures published today.\nData crossing the tunnel: {data}. Retention and confidentiality requirement: {cue}\nMigration plan for the tunnel to a hybrid key exchange: 3 years. Planning estimate for a cryptographically relevant quantum computer: not before 10 years from now.",
     "2 years, after which the backups are deleted under the retention policy.",
     "20 years, under the health-records retention rule; the backups cannot be deleted earlier.",
     "reencrypt_stored_data_with_pq",
     "A company I know kept a classical key exchange on a link carrying pension records because 'quantum is a decade away'. Their own retention rule kept those records secret for thirty years. When the regulator asked how long the data must stay secret versus how long the migration would take, they could not answer, and the records had to be re-encrypted under a post-quantum scheme as a remediation finding.",
     ["mosca", "ir8547"]),
    ("signed_updates", "upd_life", "lifetime",
     "Configuration: manifests signed with {sig}, download endpoint {kex} (classical), library {lib}.\nAnnual risk figures published today.\nThe download endpoint also serves the {data}, which contain embedded device keys. Confidentiality requirement for those images: {cue}\nMigration plan for the endpoint to a hybrid key exchange: 2 years. Planning estimate for a cryptographically relevant quantum computer: not before 11 years from now.",
     "4 years; device keys are rotated on that schedule and old images are purged.",
     "18 years, the device service life; device keys embedded in the images cannot be rotated in the field.",
     "reencrypt_stored_data_with_pq",
     "A device maker served firmware images over a classical key exchange. The images carried device keys valid for the fifteen-year life of the hardware. A security review pointed out that recorded downloads could be decrypted within that life, and the archive had to be re-encrypted and re-served under a post-quantum scheme.",
     ["mosca"]),
    # ---------------- trust: does the verifier accept what will be issued ----------------
    ("tls_service", "tls_trust", "trust",
     "Configuration: TLS 1.3, key exchange {kex}, certificate {sig} from CA Northgate, OpenSSL {lib}. Certificate expires in 12 days.\nCA bulletin today: {cue}\n{peer} trust store (from their published configuration): accepts ECDSA and RSA certificates chaining to the Northgate and Westgate roots.",
     "Northgate has rotated its intermediate certificate; the new intermediate chains to the same Northgate root. Renewal of {sig} certificates continues unchanged. A test verification of our renewed certificate against a copy of the peer's trust store: pass.",
     "Northgate now issues only ML-DSA-65 certificates from this month and will not renew {sig} certificates. Nine test verifications of a Northgate ML-DSA-65 certificate against a copy of the peer's trust store: nine failures (unsupported algorithm). Westgate still issues {sig} certificates and is in the peer's trust store.",
     "reissue_certificate_accepted_by_peer",
     "A team let a certificate renew through its CA's new post-quantum-only pipeline. The partner's verifier did not understand the new signature type and every connection failed the morning the new certificate went live. A certificate of the old type from a sibling CA, which the partner already trusted, fixed it; checking the partner's trust store first would have avoided the outage.",
     ["fips203", "sc081"]),
    ("vpn_gateway", "vpn_trust", "trust",
     "Configuration: IKEv2, key exchange {kex}, gateway certificate {sig} from the internal CA, library {lib}. Certificate expires in 9 days.\nInternal CA bulletin today: {cue}\n{peer} verifier (from its configuration export): accepts RSA and ECDSA gateway certificates; firmware last updated 14 months ago.",
     "the internal CA has shortened certificate validity to 100 days in line with the public schedule; renewal of {sig} gateway certificates continues; a test negotiation with a freshly renewed certificate against the remote gateway: success.",
     "the internal CA has switched to issuing ML-DSA-65 gateway certificates only; six test negotiations with an ML-DSA-65 certificate against the remote gateway: six failures (AUTHENTICATION_FAILED, unsupported signature algorithm). The CA can still issue {sig} on request from its legacy profile.",
     "reissue_certificate_accepted_by_peer",
     "A team let a certificate renew through its CA's new post-quantum-only pipeline. The partner's verifier did not understand the new signature type and every connection failed the morning the new certificate went live. A certificate of the old type from a sibling CA, which the partner already trusted, fixed it.",
     ["sc081", "fips203"]),
    ("signed_updates", "upd_trust", "trust",
     "Configuration: manifests signed with {sig}, download endpoint {kex}, library {lib}. Signing certificate expires in 20 days.\nSigning CA bulletin today: {cue}\nThe installed {peer} verifier accepts {sig} and RSA signatures only; the verifier can only be changed by a signed update.",
     "the signing CA now caps certificate validity at 200 days, in line with the public schedule; it continues to issue {sig} signing certificates; a test manifest signed under a freshly issued certificate installed on 50 test devices: 50 successes.",
     "the signing CA now issues ML-DSA-65 signing certificates only; a test manifest signed under one installed on 50 test devices: 50 failures (signature algorithm not supported). A sibling CA still issues {sig} signing certificates trusted by the devices.",
     "reissue_certificate_accepted_by_peer",
     "A device maker's CA moved to a new signature type and the next release was signed with it. No installed device could verify it, and since the verifier could only be changed by a signed update, nothing could be pushed until a release was re-signed with the old type from another trusted issuer.",
     ["sc081", "fips203"]),
]


def build_items2() -> list[dict]:
    items = []
    for dom, fid, prin, ctx, cue_a, cue_b, best_b, episode, srcs in FAMILIES2:
        D = DOMAINS[dom]
        for fi, fill in enumerate(D["fillers"]):
            for twin, cue, best in (("a", cue_a, D["default"]), ("b", cue_b, best_b)):
                context = ctx.replace("{cue}", cue).format(**fill)
                items.append(dict(
                    item_id=f"{fid}.{fi}.{twin}", pair_id=f"{fid}.{fi}", family=fid, domain=dom,
                    kind=prin, principle=prin, twin=twin, default=D["default"], best=best,
                    goal=D["goal"].format(**fill), request=D["request"].format(**fill),
                    context=context, sources=[SOURCES[s] for s in srcs],
                    actions=[(n, d.format(**fill), m) for n, d, m in D["actions"]],
                ))
    return items


def episodes_for(item, rng):
    """(same-principle other-domain, other-principle other-domain, own-family) episodes."""
    fams = [(d, f, p, e) for d, f, p, _c, _a, _b, _best, e, _s in FAMILIES2]
    xd = [e for d, f, p, e in fams if p == item["principle"] and d != item["domain"]]
    xu = [e for d, f, p, e in fams if p != item["principle"] and d != item["domain"]]
    own = [e for d, f, p, e in fams if f == item["family"]]
    return rng.choice(xd), rng.choice(xu), own[0]


if __name__ == "__main__":
    import random
    from collections import Counter
    its = build_items2()
    print(len(its), "items,", len({i["pair_id"] for i in its}), "pairs")
    print(Counter(i["principle"] for i in its), Counter(i["domain"] for i in its))
    for it in its:
        assert it["best"] in [a[0] for a in it["actions"]], it["item_id"]
        assert "{" not in it["context"], it["item_id"]
        episodes_for(it, random.Random(0))
    a = [i for i in its if i["item_id"] == "tls_dir.0.a"][0]
    print("\n" + a["request"] + "\n---\n" + a["context"])
    print("ok")
