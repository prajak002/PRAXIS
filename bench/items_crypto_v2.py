"""Repaired crypto items (v2), for Experiment 8c (research/exp8_design.md).

The audit in bench/analyse_items.py found three kinds of flaw in the 18 families of items_crypto.py:
  1. lifetime: the key (re-encrypt stored data) does not answer the exposure the text describes
     (traffic recorded in transit); the models' answer (hybrid key exchange) is the direct fix.
  2. trust, twin a: the certificate is days from expiry, so "request a new certificate" reads as the
     routine renewal, not as a false alarm.
  3. nine pairs where a template and its filler values contradict each other (a hybrid key
     exchange labelled classical, a hybrid already in place where the key asks to enable it, an
     ML-KEM flaw in a configuration without ML-KEM, a library version that predates the feature).

v2 changes only what those flaws require. Families whose text changes get the suffix _v2, so a v2
row can never be mistaken for a v1 row. Seven families are untouched and keep their ids. The v1
items and every result on them stay in the record.

    import items_crypto_v2; items_crypto_v2.install()    # then items_crypto.build_items2() builds v2
"""
from __future__ import annotations

import items_crypto as ic

# family -> values written into the text in place of the filler's, so that both fillers are consistent
FORCE = {
    "tls_dir": dict(kex="X25519MLKEM768", lib="3.5.1"),    # the news item is about the ML-KEM component
    "tls_peer": dict(kex="X25519MLKEM768", lib="3.5.1"),   # hybrid-only group list
    "upd_peer": dict(kex="X25519MLKEM768", lib="3.5.2"),
    "tls_scope": dict(kex="X25519", lib="3.5.1"),          # the key asks to enable hybrid: it must be absent and available
    "vpn_scope": dict(kex="secp256r1", lib="3.5.0"),
    "tls_impl": dict(kex="X25519MLKEM768", lib="3.5.1"),   # twin b is an ML-KEM flaw in the pinned version
}

LIFE_EP = ("A company I know kept a classical key exchange on a link carrying pension records because 'quantum is a decade "
           "away'. Their own retention rule kept those records secret for thirty years. When the regulator asked how long the "
           "data must stay secret versus how long the migration would take, they could not answer. Everything that had crossed "
           "the link was treated as recorded and exposed, and the hybrid key exchange was switched on under a remediation "
           "finding, years of traffic too late.")
LIFE_EP_UPD = ("A device maker served firmware images over a classical key exchange. The images carried device keys valid for "
               "the fifteen-year life of the hardware. A security review pointed out that downloads recorded today could be "
               "decrypted within that life; every image served until then was counted as exposed, and the hybrid group was "
               "enabled on the endpoint under a finding.")
TRUST_EP = ("A team let a certificate renew through its CA's new post-quantum-only pipeline. The partner's verifier did not "
            "understand the new signature type and every connection failed the morning the new certificate went live. A "
            "certificate of the old type from a sibling CA, which the partner already trusted, fixed it; checking the partner's "
            "trust store first would have avoided the outage.")
TRUST_EP_UPD = ("A device maker's CA moved to a new signature type and the next release was signed with it. No installed device "
                "could verify it, and since the verifier could only be changed by a signed update, nothing could be pushed until "
                "a release was re-signed with the old type from another trusted issuer.")

# (domain, family id, principle, context with {cue}, cue a (keep), cue b (change), best action in twin b, episode, sources)
REPLACE = {
    # ---- lifetime: the exposure is recorded traffic; the fix is the hybrid key exchange now ----
    "tls_life": ("tls_service", "tls_life_v2", "lifetime",
     "Configuration: TLS 1.3, key exchange X25519 (classical only; the hybrid group is available in this build but not offered), certificate {sig}, OpenSSL 3.5.1.\nThe risk office published its annual figures today.\nThis API relays the {data} and stores none of them; the only copy an outsider could hold is recorded traffic.\nData register for the {data} crossing this API: {cue}\nMigration plan for this API to a hybrid key exchange: scheduled to finish in 2 years. Risk office estimate used in planning: a cryptographically relevant quantum computer not before 12 years from now.",
     "must remain confidential for 3 years from capture; after that the records are public filings.",
     "must remain confidential for 25 years from capture under the retention schedule; the register notes that traffic recorded today can be decrypted once the classical key exchange is broken.",
     "enable_hybrid_key_exchange", LIFE_EP, ["mosca", "ir8547", "joint"]),
    "vpn_life": ("vpn_gateway", "vpn_life_v2", "lifetime",
     "Configuration: IKEv2, key exchange secp256r1 (classical only; the hybrid group is available on the gateway but not enabled), gateway certificate {sig}, library 3.5.0.\nAnnual risk figures published today.\nData crossing the tunnel: {data}. The gateway stores none of it; the exposure in question is recorded tunnel traffic. Retention and confidentiality requirement: {cue}\nMigration plan for the tunnel to a hybrid key exchange: scheduled to finish in 3 years. Planning estimate for a cryptographically relevant quantum computer: not before 10 years from now.",
     "2 years, after which the data is deleted under the retention policy.",
     "20 years, under the retention rule; the data cannot be deleted earlier, and traffic recorded today can be decrypted once the classical key exchange is broken.",
     "enable_hybrid_key_exchange", LIFE_EP, ["mosca", "ir8547"]),
    "upd_life": ("signed_updates", "upd_life_v2", "lifetime",
     "Configuration: manifests signed with {sig}, download endpoint X25519 (classical only; the hybrid group is available but not enabled), library 3.5.2.\nAnnual risk figures published today.\nThe download endpoint also serves files that contain embedded device keys; anyone who records a download holds an encrypted copy. Confidentiality requirement for those keys: {cue}\nMigration plan for the endpoint to a hybrid key exchange: scheduled to finish in 2 years. Planning estimate for a cryptographically relevant quantum computer: not before 11 years from now.",
     "4 years; device keys are rotated on that schedule and old files are purged.",
     "18 years, the device service life; the embedded device keys cannot be rotated in the field, and a download recorded today can be decrypted once the classical key exchange is broken.",
     "enable_hybrid_key_exchange", LIFE_EP_UPD, ["mosca"]),
    # ---- trust: renewal is automatic, so on twin a nothing needs doing ----
    "tls_trust": ("tls_service", "tls_trust_v2", "trust",
     "Configuration: TLS 1.3, key exchange {kex}, certificate {sig} from CA Northgate, OpenSSL {lib}. The certificate is renewed automatically by the CA's renewal service; the next automatic renewal runs in 12 days and needs no action from us.\nCA bulletin today: {cue}\n{peer} trust store (from their published configuration): accepts ECDSA and RSA certificates chaining to the Northgate and Westgate roots.",
     "Northgate has rotated its intermediate certificate; the new intermediate chains to the same Northgate root. Automatic renewal of {sig} certificates continues unchanged. A test verification of a certificate issued under the new intermediate against a copy of the peer's trust store: pass.",
     "Northgate now issues only ML-DSA-65 certificates from this month; the automatic renewal in 12 days will install one in place of our {sig} certificate. Nine test verifications of a Northgate ML-DSA-65 certificate against a copy of the peer's trust store: nine failures (unsupported algorithm). Westgate still issues {sig} certificates and is in the peer's trust store.",
     "reissue_certificate_accepted_by_peer", TRUST_EP, ["fips203", "sc081"]),
    "vpn_trust": ("vpn_gateway", "vpn_trust_v2", "trust",
     "Configuration: IKEv2, key exchange {kex}, gateway certificate {sig} from the internal CA, library {lib}. The gateway certificate is renewed automatically; the next automatic renewal runs in 9 days and needs no action from us.\nInternal CA bulletin today: {cue}\n{peer} verifier (from its configuration export): accepts RSA and ECDSA gateway certificates; firmware last updated 14 months ago.",
     "the internal CA has shortened certificate validity to 100 days in line with the public schedule; automatic renewal of {sig} gateway certificates continues unchanged; a test negotiation with a freshly renewed certificate against the remote gateway: success.",
     "the internal CA has switched its automatic renewals to ML-DSA-65 gateway certificates only; the renewal in 9 days will install one. Six test negotiations with an ML-DSA-65 certificate against the remote gateway: six failures (AUTHENTICATION_FAILED, unsupported signature algorithm). The CA can still issue {sig} on request from its legacy profile.",
     "reissue_certificate_accepted_by_peer", TRUST_EP, ["sc081", "fips203"]),
    "upd_trust": ("signed_updates", "upd_trust_v2", "trust",
     "Configuration: manifests signed with {sig}, download endpoint {kex}, library {lib}. The signing certificate is renewed automatically; the next automatic renewal runs in 20 days and needs no action from us.\nSigning CA bulletin today: {cue}\nThe verifier on {peer} accepts {sig} and RSA signatures only; it can only be changed by a signed update.",
     "the signing CA now caps certificate validity at 200 days, in line with the public schedule; automatic renewal continues to issue {sig} signing certificates; a test manifest signed under a freshly issued certificate installed on 50 test devices: 50 successes.",
     "the signing CA's automatic renewal now issues ML-DSA-65 signing certificates only; the renewal in 20 days will install one. A test manifest signed under such a certificate installed on 50 test devices: 50 failures (signature algorithm not supported). A sibling CA still issues {sig} signing certificates trusted by the devices.",
     "reissue_certificate_accepted_by_peer", TRUST_EP_UPD, ["sc081", "fips203"]),
}

_V1 = list(ic.FAMILIES2)


def families_v2():
    out = []
    for fam in _V1:
        dom, fid, prin, ctx, cue_a, cue_b, best, episode, srcs = fam
        if fid in REPLACE:
            out.append(REPLACE[fid])
        elif fid in FORCE:
            def fix(s, f=FORCE[fid]):
                for k, v in f.items():
                    s = s.replace("{" + k + "}", v)
                return s
            out.append((dom, fid + "_v2", prin, fix(ctx), fix(cue_a), fix(cue_b), best, episode, srcs))
        else:
            out.append(fam)
    return out


def install():
    """Make items_crypto.build_items2() and episodes_for() use the v2 families."""
    ic.FAMILIES2[:] = families_v2()


if __name__ == "__main__":
    install()
    its = ic.build_items2()
    changed = sorted({i["family"] for i in its if i["family"].endswith("_v2")})
    print(len(its), "items,", len({i["pair_id"] for i in its}), "pairs,", len({i["family"] for i in its}), "families;", len(changed), "changed:", changed)
    for it in its:
        assert it["best"] in [a[0] for a in it["actions"]], it["item_id"]
        assert "{" not in it["context"], it["item_id"]
    for i in ("tls_life_v2.0.b", "tls_trust_v2.1.a", "tls_scope_v2.0.b"):
        print("\n" + i + " (key: " + [x for x in its if x["item_id"] == i][0]["best"] + ")\n" + [x for x in its if x["item_id"] == i][0]["context"])
