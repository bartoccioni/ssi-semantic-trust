#!/usr/bin/env python3
"""Generate the example Verifiable Credentials implementing the AgentNet Trust Architecture Document
(topics/tad-example-agentic-ecosystem.MD).

The credentials are unsecured VC Data Model 2.0 documents: in a real deployment each of them is secured
(VC-JOSE-COSE / SD-JWT, see the TAD Technical Details). All the keys are derived from public seeds and
MUST NOT be used for anything but this example.

Conventions:
- the digest of a credential (parentPartyCredentialDigest, digestSRI) is the SRI sha384 digest of its
  canonical JSON (keys sorted, no whitespace);
- publicKeyDigest is the SRI sha384 digest of the RFC 7638 thumbprint input of the public JWK;
- links to private credentials (urn:uuid ids) are resolved against the credentials of the same
  Verifiable Presentation.

Run: python3 generate.py   (writes credentials/, status-lists/, presentations/, keys/)
"""
import base64
import gzip
import hashlib
import json
import uuid
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec

HERE = Path(__file__).resolve().parent
CONTEXTS = [
    "https://www.w3.org/ns/credentials/v2",
    "https://w3id.org/sem-trust/v1/context.jsonld",
    "https://trust.agentnet.example/context.jsonld",
]
VC_V2 = "https://www.w3.org/ns/credentials/v2"
TRUST = "https://trust.agentnet.example"
SCOPE_URL = f"{TRUST}/trust-scope"
VOCAB = "https://agentnet.example/vocab#"
ISSUED = "2026-12-11T09:00:00Z"
ONE_YEAR = "2027-12-11T09:00:00Z"
P256_ORDER = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def v(term):
    return VOCAB + term


def b64u(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def b58(data):
    n, out = int.from_bytes(data, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(data) - len(data.lstrip(b"\0"))) + out


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sri(data):
    return "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode()


def urn(name):
    return "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "agentnet-example:" + name))


class Key:
    """A deterministic example P-256 key, identified by did:key (did=None) or by a did:web."""

    def __init__(self, seed, did=None, fragment="key-1"):
        d = int.from_bytes(hashlib.sha256(f"agentnet-example-key:{seed}".encode()).digest(), "big")
        pub = ec.derive_private_key(d % (P256_ORDER - 1) + 1, ec.SECP256R1()).public_key().public_numbers()
        x, y = pub.x.to_bytes(32, "big"), pub.y.to_bytes(32, "big")
        self.jwk = {"crv": "P-256", "kty": "EC", "x": b64u(x), "y": b64u(y)}
        if did is None:
            multibase = "z" + b58(b"\x80\x24" + bytes([2 + (pub.y & 1)]) + x)  # p256-pub multicodec
            self.did, self.kid = f"did:key:{multibase}", f"did:key:{multibase}#{multibase}"
        else:
            self.did, self.kid = did, f"{did}#{fragment}"
        self.digest = sri(canonical(self.jwk))


class StatusList:
    def __init__(self, url, issuer):
        self.url, self.issuer, self.next = url, issuer, 0

    def entry(self):
        idx, self.next = self.next, self.next + 1
        return {"id": f"{self.url}#{idx}", "type": "BitstringStatusListEntry", "statusPurpose": "revocation",
                "statusListIndex": str(idx), "statusListCredential": self.url}

    def credential(self):
        bits = gzip.compress(bytes(16384), mtime=0)  # 131072 bits, all 0 (nothing revoked)
        return {"@context": [VC_V2], "id": self.url, "type": ["VerifiableCredential", "BitstringStatusListCredential"],
                "issuer": self.issuer.did, "validFrom": ISSUED,
                "credentialSubject": {"id": f"{self.url}#list", "type": "BitstringStatusList",
                                      "statusPurpose": "revocation", "encodedList": "u" + b64u(bits)}}


def vc(cid, types, issuer, subject, valid_until=None, status=None, **extra):
    c = {"@context": CONTEXTS, "type": ["VerifiableCredential", *types]}
    if cid:
        c["id"] = cid
    c.update({"issuer": issuer.did, "validFrom": ISSUED})
    if valid_until:
        c["validUntil"] = valid_until
    c["credentialSubject"] = subject
    if status:
        c["credentialStatus"] = status.entry()
    c.update(extra)
    return c


def tdi(cid, issuer, key, controller, level, valid_until=ONE_YEAR, **claims):
    types = ["TrustedDigitalIdentityCredential"] + (["AgentTrustedDigitalIdentityCredential"] if claims else [])
    subject = {"id": key.did, "type": "TrustedDigitalIdentity", "publicKeyId": key.kid,
               "publicKeyDigest": key.digest, "controller": controller, "level": level, **claims}
    return vc(cid, types, issuer, subject, valid_until)


def tip(cid, issuer, provider, tdi_url, provider_type, kind, endpoint):
    subject = {"id": provider.did, "type": "TrustedIdentityProvider", "trustedIssuer": tdi_url,
               "providerType": provider_type, "kind": kind, "endpoint": endpoint}
    return vc(cid, ["TrustedIdentityProviderCredential"], issuer, subject, ONE_YEAR)


def party(subject_key, holder_tdi, roles, permissions, attributes=(), delegatable=False, parent=None, **claims):
    s = {"id": subject_key.did, "type": "Party", "holderIdentity": holder_tdi, "trustScope": SCOPE_URL,
         "identityRoles": [v(r) for r in roles], "identityPermissions": [v(p) for p in permissions]}
    if attributes:
        s["identityAttributes"] = [v(a) for a in attributes]
    s["delegatable"] = delegatable
    if parent:
        s["parentPartyCredential"] = parent["id"]
        s["parentPartyCredentialDigest"] = sri(canonical(parent))
    s.update(claims)
    return s


def main():
    # ----- keys -----
    owner = Key("owner", "did:web:trust.agentnet.example", "owner-key-1")
    qtsp = Key("qtsp", "did:web:qtsp.example")
    member_idp = Key("member-idp", "did:web:trust.agentnet.example:member-idp")
    agent_idp = Key("agent-idp", "did:web:trust.agentnet.example:agent-idp")
    membership = Key("membership", "did:web:trust.agentnet.example:membership")
    certification = Key("certification", "did:web:trust.agentnet.example:certification")
    staywell = Key("staywell", "did:web:staywell.example")
    wayfinder = Key("wayfinder", "did:web:wayfinder.example")
    alice, bob = Key("alice-wallet"), Key("bob-wallet")
    travel, hotel, anonymous = Key("travel-agent"), Key("hotel-agent"), Key("anonymous-agent")

    # ----- status lists -----
    sl_membership = StatusList(f"{TRUST}/membership/status/1", membership)
    sl_certification = StatusList(f"{TRUST}/certification/status/1", certification)
    sl_staywell = StatusList("https://staywell.example/status/1", staywell)
    sl_alice = StatusList("https://wallet.example/status/a7c1f3", alice)
    sl_travel = StatusList("https://agents.wayfinder.example/status/travel-agent", travel)

    creds = {}

    # ----- Who: Trust Scope Owner bootstraps the providers -----
    u = {n: f"{TRUST}/credentials/tdi/{n}" for n in ("qtsp", "member-idp", "agent-idp", "membership", "certification")}
    creds["tdi-qtsp"] = tdi(u["qtsp"], owner, qtsp, "Machine", "Scoped")
    creds["tdi-member-idp"] = tdi(u["member-idp"], owner, member_idp, "Machine", "Scoped")
    creds["tdi-agent-idp"] = tdi(u["agent-idp"], owner, agent_idp, "Machine", "Scoped")
    creds["tdi-membership-office"] = tdi(u["membership"], owner, membership, "Machine", "Scoped")
    creds["tdi-certification-office"] = tdi(u["certification"], owner, certification, "Machine", "Scoped")

    tip_urls = {n: f"{TRUST}/credentials/tip/{n}" for n in ("qtsp", "member-idp", "agent-idp")}
    creds["tip-qtsp"] = tip(tip_urls["qtsp"], owner, qtsp, u["qtsp"], "Both", "OTHER",
                            "https://ec.europa.eu/tools/lotl/eu-lotl.xml")
    creds["tip-member-idp"] = tip(tip_urls["member-idp"], owner, member_idp, u["member-idp"], "SSI", "API",
                                  f"{TRUST}/member-idp/trusted-list")
    creds["tip-agent-idp"] = tip(tip_urls["agent-idp"], owner, agent_idp, u["agent-idp"], "SSI", "API",
                                 f"{TRUST}/agent-idp/trusted-list")

    creds["trust-scope"] = vc(SCOPE_URL, ["TrustScopeCredential"], owner, {
        "id": f"{SCOPE_URL}#scope", "type": "TrustScope",
        "scopeDescription": "An ecosystem where AI agents, acting on behalf of persons and organisations, discover, "
                            "negotiate and purchase digital services offered by other members' agents",
        "trustedIssuers": [u["membership"], u["certification"]],
        "vocabularies": ["https://w3id.org/sem-trust/v1/", f"{TRUST}/vocab.ttl"],
        "schemas": [f"{TRUST}/shapes.ttl"],
        "trustedIdentityProviders": list(tip_urls.values()),
        "hasScopePolicy": [f"{TRUST}/policy/r{i}" for i in range(1, 8)],
    }, ONE_YEAR)

    creds["trust-relation-partnernet"] = vc(f"{TRUST}/trust-relations/partnernet", ["TrustRelationCredential"], owner, {
        "id": f"{TRUST}/trust-relations/partnernet#relation", "type": "TrustRelation",
        "trustorScope": SCOPE_URL, "trustedScope": "https://trust.partnernet.example/trust-scope",
        "hasPolicy": [f"{TRUST}/policy/partnernet"],
        "mappings": [
            {"type": "TrustMapping", "trusted": "https://partnernet.example/vocab#DelegatedAgentCredential",
             "translated": v("AgentPartyCredential")},
            {"type": "TrustMapping", "trusted": "https://partnernet.example/vocab#Browse", "translated": v("Discover")},
            {"type": "TrustMapping", "trusted": "https://partnernet.example/vocab#Quote", "translated": v("Negotiate")},
        ],
    }, ONE_YEAR)

    # ----- Member Organisations -----
    tdi_staywell_url = f"{TRUST}/member-idp/tdi/staywell"
    tdi_wayfinder_url = f"{TRUST}/member-idp/tdi/wayfinder"
    creds["tdi-staywell"] = tdi(tdi_staywell_url, member_idp, staywell, "Machine", "Scoped")
    creds["tdi-wayfinder"] = tdi(tdi_wayfinder_url, member_idp, wayfinder, "Machine", "Scoped")
    creds["membership-staywell"] = vc(f"{TRUST}/membership/staywell", ["PartyCredential", "MembershipPartyCredential"],
        membership, party(staywell, tdi_staywell_url, ["Seller"], ["Discover", "Negotiate", "PublishOffer"],
                          ["Jurisdiction-EU"], delegatable=True,
                          legalName="StayWell Hotels", organizationIdentifier="VATIT-12345678901"),
        ONE_YEAR, sl_membership)
    creds["membership-wayfinder"] = vc(f"{TRUST}/membership/wayfinder", ["PartyCredential", "MembershipPartyCredential"],
        membership, party(wayfinder, tdi_wayfinder_url, ["Seller"], ["Discover", "PublishOffer"],
                          ["Jurisdiction-EU"], delegatable=True,
                          legalName="Wayfinder Labs", organizationIdentifier="VATIT-10987654321"),
        ONE_YEAR, sl_membership)

    code_digest = sri(b"placeholder: Wayfinder Agent 2.1.0 release artefact")
    conformance_url = f"{TRUST}/certification/wayfinder-agent-2.1.0"
    creds["agent-conformance-wayfinder-2.1.0"] = vc(conformance_url, ["AgentConformanceCredential"], certification, {
        "id": "https://wayfinder.example/releases/agent/2.1.0", "type": "AgentSoftwareRelease",
        "softwareProvider": creds["membership-wayfinder"]["id"], "softwareName": "Wayfinder Agent", "version": "2.1.0",
        "codeDigest": code_digest, "conformanceLevel": v("Autonomy-Bounded"),
        "evaluationReport": f"{TRUST}/certification/reports/wayfinder-agent-2.1.0",
    }, ONE_YEAR, sl_certification)

    # ----- Humans: Principal Person (Alice) and Legal Representative of StayWell (Bob) -----
    creds["tdi-alice"] = tdi(urn("tdi-alice"), qtsp, alice, "Human", "Qualified")
    creds["principal-alice"] = vc(urn("principal-alice"), ["PartyCredential", "PrincipalPartyCredential"], membership,
        party(alice, creds["tdi-alice"]["id"], ["Buyer"], ["Discover", "Negotiate", "Purchase"], ["Jurisdiction-EU"],
              delegatable=True, pseudonym="an-p-" + hashlib.sha256(b"alice").hexdigest()[:12]),
        ONE_YEAR, sl_membership)
    creds["tdi-bob"] = tdi(urn("tdi-bob"), qtsp, bob, "Human", "Qualified")
    creds["legal-representative-bob"] = vc(urn("legal-representative-bob"),
        ["PartyCredential", "LegalRepresentativePartyCredential"], staywell,
        party(bob, creds["tdi-bob"]["id"], ["Seller"], ["Negotiate", "PublishOffer"], delegatable=True,
              parent=creds["membership-staywell"], givenName="Bob", surname="Example",
              mandate="Publish offers and sign framework agreements on behalf of StayWell Hotels"),
        ONE_YEAR, sl_staywell)

    # ----- Agents -----
    agent_tdi_url = lambda n: f"{TRUST}/agent-idp/tdi/{n}"
    creds["tdi-travel-agent"] = tdi(agent_tdi_url("travel-agent"), agent_idp, travel, "Machine", "Scoped",
                                    "2027-03-11T09:00:00Z", attestedCodeDigest=code_digest)
    creds["tdi-hotel-agent"] = tdi(agent_tdi_url("hotel-agent"), agent_idp, hotel, "Machine", "Scoped",
                                   "2027-03-11T09:00:00Z", attestedCodeDigest=code_digest)
    creds["tdi-anonymous-agent"] = tdi(agent_tdi_url("anonymous-agent-1"), agent_idp, anonymous, "Anonymous", "Scoped",
                                       "2027-03-11T09:00:00Z")
    mandate = "Travel services for the trip of 2027-03"
    creds["agent-travel"] = vc(urn("agent-travel"), ["PartyCredential", "AgentPartyCredential"], alice,
        party(travel, creds["tdi-travel-agent"]["id"], ["Buyer"], ["Discover", "Negotiate", "Purchase"],
              delegatable=True, parent=creds["principal-alice"], mandate=mandate, spendingLimit=2000,
              currency="EUR", autonomyLevel=v("Autonomy-Bounded"), agentSoftware=conformance_url),
        "2027-01-10T09:00:00Z", sl_alice)
    creds["agent-hotel"] = vc(urn("agent-hotel"), ["PartyCredential", "AgentPartyCredential"], travel,
        party(hotel, creds["tdi-hotel-agent"]["id"], ["Buyer"], ["Discover", "Negotiate", "Purchase"],
              delegatable=False, parent=creds["agent-travel"], mandate=mandate, spendingLimit=800,
              currency="EUR", autonomyLevel=v("Autonomy-Bounded"), agentSoftware=conformance_url),
        "2027-01-05T09:00:00Z", sl_travel)

    # ----- Offer and human-in-the-loop authorisation (rule R3: 650 EUR > 500 EUR) -----
    offer_url = "https://staywell.example/offers/2027-03-0042"
    terms_url = "https://staywell.example/terms/v3"
    creds["offer-staywell"] = vc(offer_url, ["OfferCredential"], staywell, {
        "id": f"{offer_url}#offer", "type": "Offer", "seller": creds["membership-staywell"]["id"],
        "description": "Double room, 4 nights, from 2027-03-14 to 2027-03-18",
        "price": 650, "currency": "EUR", "terms": terms_url,
    }, "2026-12-20T23:59:59Z",
        relatedResource=[{"id": terms_url, "digestSRI": sri(b"placeholder: StayWell terms and conditions v3")}])
    creds["purchase-authorisation-alice"] = vc(urn("purchase-authorisation-alice"),
        ["AssertionCredential", "PurchaseAuthorisation"], alice, {
            "id": offer_url, "type": "OfferCredential", "assertionType": "Permission",
            "humanIdentity": creds["tdi-alice"]["id"], "digestSRI": sri(canonical(creds["offer-staywell"])),
        }, status=sl_alice)

    # ----- Presentation: the hotel agent asks the Settlement Service to execute the purchase -----
    vp = {"@context": [VC_V2], "id": urn("vp-hotel-agent-purchase"), "type": ["VerifiablePresentation"],
          "holder": hotel.did,
          "verifiableCredential": [creds[n] for n in ("agent-hotel", "agent-travel", "principal-alice", "tdi-alice",
                                                       "offer-staywell", "purchase-authorisation-alice")]}

    # ----- write -----
    for folder in ("credentials", "status-lists", "presentations", "keys"):
        (HERE / folder).mkdir(exist_ok=True)
        for old in (HERE / folder).glob("*.json"):
            old.unlink()

    def write(path, obj):
        path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

    for i, (name, cred) in enumerate(creds.items(), 1):
        write(HERE / "credentials" / f"{i:02d}-{name}.json", cred)
    for sl in (sl_membership, sl_certification, sl_staywell, sl_alice, sl_travel):
        write(HERE / "status-lists" / (sl.url.split("://", 1)[1].replace("/", "_") + ".json"), sl.credential())
    write(HERE / "presentations" / "hotel-agent-purchase.json", vp)
    keys = [owner, qtsp, member_idp, agent_idp, membership, certification, staywell, wayfinder,
            alice, bob, travel, hotel, anonymous]
    write(HERE / "keys" / "public-keys.json",
          [{"publicKeyId": k.kid, "publicKeyJwk": k.jwk, "publicKeyDigest": k.digest} for k in keys])
    print(f"{len(creds)} credentials, 5 status lists, 1 presentation, {len(keys)} public keys")


if __name__ == "__main__":
    main()
