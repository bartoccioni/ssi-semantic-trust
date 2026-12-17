#!/usr/bin/env python3
"""Generate the example Verifiable Credentials implementing the TaskMesh Trust Architecture Document
(topics/tad-example-delegated-agents.MD).

The credentials are unsecured VC Data Model 2.0 documents: in a real deployment each of them is secured
(VC-JOSE-COSE / SD-JWT, see the TAD Technical Details). All the keys are derived from public seeds and
MUST NOT be used for anything but this example.

Conventions (the same as the AgentNet example):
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
    "https://trust.taskmesh.example/context.jsonld",
]
VC_V2 = "https://www.w3.org/ns/credentials/v2"
TRUST = "https://trust.taskmesh.example"
SCOPE_URL = f"{TRUST}/trust-scope"
VOCAB = "https://taskmesh.example/vocab#"
ISSUED = "2026-12-17T09:00:00Z"
ONE_YEAR = "2027-12-17T09:00:00Z"
NINETY_DAYS = "2027-03-17T09:00:00Z"
GATEWAY = "https://pay.taskmesh.example"
CLINIC = "https://smile-dental.example"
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
    return "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "taskmesh-example:" + name))


class Key:
    """A deterministic example P-256 key, identified by did:key (did=None) or by a did:web."""

    def __init__(self, seed, did=None, fragment="key-1"):
        d = int.from_bytes(hashlib.sha256(f"taskmesh-example-key:{seed}".encode()).digest(), "big")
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


def vc(cid, types, issuer, subject, valid_until=None, status=None, valid_from=ISSUED, **extra):
    c = {"@context": CONTEXTS, "type": ["VerifiableCredential", *types]}
    if cid:
        c["id"] = cid
    c.update({"issuer": issuer.did, "validFrom": valid_from})
    if valid_until:
        c["validUntil"] = valid_until
    c["credentialSubject"] = subject
    if status:
        c["credentialStatus"] = status.entry()
    c.update(extra)
    return c


def tdi(cid, issuer, key, controller, level, valid_until=ONE_YEAR):
    subject = {"id": key.did, "type": "TrustedDigitalIdentity", "publicKeyId": key.kid,
               "publicKeyDigest": key.digest, "controller": controller, "level": level}
    return vc(cid, ["TrustedDigitalIdentityCredential"], issuer, subject, valid_until)


def tip(cid, issuer, provider, tdi_url, provider_type, kind, endpoint):
    subject = {"id": provider.did, "type": "TrustedIdentityProvider", "trustedIssuer": tdi_url,
               "providerType": provider_type, "kind": kind, "endpoint": endpoint}
    return vc(cid, ["TrustedIdentityProviderCredential"], issuer, subject, ONE_YEAR)


def party(subject_key, holder_tdi, roles, permissions, attributes=(), delegatable=False, parent=None, **claims):
    s = {"id": subject_key.did, "type": "Party", "holderIdentity": holder_tdi, "trustScope": SCOPE_URL}
    if roles:
        s["identityRoles"] = [v(r) for r in roles]
    s["identityPermissions"] = [v(p) for p in permissions]
    if attributes:
        s["identityAttributes"] = [v(a) for a in attributes]
    s["delegatable"] = delegatable
    if parent:
        s["parentPartyCredential"] = parent["id"]
        s["parentPartyCredentialDigest"] = sri(canonical(parent))
    s.update(claims)
    return s


def action_request(name, agent, delegation, permission, description, valid_from, valid_until, **claims):
    subject = {"id": urn(name + "#action"), "type": "ActionRequest", "requestedPermission": v(permission),
               "delegation": delegation["id"], "description": description, **claims}
    return vc(urn(name), ["ActionRequestCredential"], agent, subject, valid_until, valid_from=valid_from,
              relatedResource=[{"id": delegation["id"], "digestSRI": sri(canonical(delegation))}])


def main():
    # ----- keys -----
    owner = Key("owner", "did:web:trust.taskmesh.example", "owner-key-1")
    idp = Key("idp", "did:web:trust.taskmesh.example:idp")
    registry = Key("registry", "did:web:trust.taskmesh.example:registry")
    carla, assistant = Key("carla-wallet"), Key("assistant-agent")

    # ----- status lists -----
    sl_registry = StatusList(f"{TRUST}/registry/status/1", registry)
    sl_carla = StatusList("https://wallet.example/status/c2b9e4", carla)

    creds = {}

    # ----- Who: the Trust Scope Owner bootstraps the two providers -----
    tdi_idp_url, tdi_registry_url = f"{TRUST}/credentials/tdi/idp", f"{TRUST}/credentials/tdi/registry"
    tip_idp_url = f"{TRUST}/credentials/tip/idp"
    creds["tdi-idp"] = tdi(tdi_idp_url, owner, idp, "Machine", "Scoped")
    creds["tdi-registry"] = tdi(tdi_registry_url, owner, registry, "Machine", "Scoped")
    creds["tip-idp"] = tip(tip_idp_url, owner, idp, tdi_idp_url, "SSI", "API", f"{TRUST}/idp/trusted-list")
    creds["trust-scope"] = vc(SCOPE_URL, ["TrustScopeCredential"], owner, {
        "id": f"{SCOPE_URL}#scope", "type": "TrustScope",
        "scopeDescription": "An ecosystem where human users, directly or through their AI agents, access the services "
                            "(documents, calendars, payments) offered by TaskMesh service providers. Agents act with "
                            "minimal permissions unless a user delegates part of their own permissions for a specific task",
        "trustedIssuers": [tdi_registry_url],
        "vocabularies": ["https://w3id.org/sem-trust/v1/", f"{TRUST}/vocab.ttl"],
        "schemas": [f"{TRUST}/shapes.ttl"],
        "trustedIdentityProviders": [tip_idp_url],
        "hasScopePolicy": [f"{TRUST}/policy/{p}" for p in ("r1", "r2", "r3-r5", "r6")],
    }, ONE_YEAR)

    # ----- Human User: Carla -----
    creds["tdi-carla"] = tdi(urn("tdi-carla"), idp, carla, "Human", "Standard")
    account_id = "tm-u-" + hashlib.sha256(b"carla").hexdigest()[:12]
    creds["user-carla"] = vc(urn("user-carla"), ["PartyCredential", "UserPartyCredential"], registry,
        party(carla, creds["tdi-carla"]["id"], ["Member"],
              ["Discover", "ReadData", "WriteData", "ShareData", "Pay", "ManageAccount"], ["Adult"],
              delegatable=True, accountId=account_id, displayName="Carla"),
        ONE_YEAR, sl_registry)
    terms_url = f"{TRUST}/terms/ai-agents/v1"
    creds["agent-terms-acknowledgement-carla"] = vc(urn("agent-terms-acknowledgement-carla"),
        ["AssertionCredential", "AgentTermsAcknowledgement"], carla, {
            "id": terms_url, "type": "AgentTerms", "assertionType": "Acknowledge",
            "humanIdentity": creds["tdi-carla"]["id"],
            "digestSRI": sri(b"placeholder: TaskMesh AI agent terms v1"),
        })

    # ----- AI Agent: Carla's assistant, onboarded with the baseline (minimal) credential -----
    tdi_assistant_url = f"{TRUST}/idp/tdi/assistant-agent"
    creds["tdi-assistant-agent"] = tdi(tdi_assistant_url, idp, assistant, "Machine", "Standard", NINETY_DAYS)
    software = "Example Assistant 1.4.0"
    creds["agent-baseline-assistant"] = vc(urn("agent-baseline-assistant"),
        ["PartyCredential", "AgentPartyCredential"], registry,
        party(assistant, tdi_assistant_url, (), ["Discover"], operator=account_id, agentSoftware=software),
        NINETY_DAYS, sl_registry)

    # ----- Just-in-time delegation: Carla delegates a subset of her permissions for one task (4 hours) -----
    creds["agent-delegated-assistant"] = vc(urn("agent-delegated-assistant"),
        ["PartyCredential", "AgentPartyCredential"], carla,
        party(assistant, tdi_assistant_url, ["Member"], ["ReadData", "WriteData", "Pay"], ["Adult"],
              delegatable=False, parent=creds["user-carla"], operator=account_id, agentSoftware=software,
              task="Book a dentist appointment in January 2027", spendingLimit=100, currency="EUR"),
        "2026-12-17T14:00:00Z", sl_carla, valid_from="2026-12-17T10:00:00Z")

    # ----- Agent actions (rule R6): a 30 EUR deposit (autonomous) or the full 90 EUR fee (needs approval) -----
    delegation = creds["agent-delegated-assistant"]
    creds["action-request-deposit"] = action_request("action-request-deposit", assistant, delegation, "Pay",
        "Pay a 30 EUR deposit to Smile Dental for the appointment of 2027-01-12 at 09:30",
        "2026-12-17T10:30:00Z", "2026-12-17T10:45:00Z",
        service=GATEWAY, amount=30, currency="EUR", recipient=CLINIC)
    creds["action-request-full-fee"] = action_request("action-request-full-fee", assistant, delegation, "Pay",
        "Pay the full 90 EUR fee to Smile Dental for the appointment of 2027-01-12 at 09:30",
        "2026-12-17T10:30:00Z", "2026-12-17T10:45:00Z",
        service=GATEWAY, amount=90, currency="EUR", recipient=CLINIC)
    full_fee = creds["action-request-full-fee"]
    creds["action-approval-carla"] = vc(urn("action-approval-carla"), ["AssertionCredential", "ActionApproval"], carla, {
        "id": full_fee["id"], "type": "ActionRequestCredential", "assertionType": "Permission",
        "humanIdentity": creds["tdi-carla"]["id"], "digestSRI": sri(canonical(full_fee)),
    }, status=sl_carla, valid_from="2026-12-17T10:35:00Z")

    # ----- Presentations: the assistant asks the Payment Gateway to execute the payment -----
    def presentation(name, *cred_names):
        return {"@context": [VC_V2], "id": urn("vp-" + name), "type": ["VerifiablePresentation"],
                "holder": assistant.did, "verifiableCredential": [creds[n] for n in cred_names]}

    vps = {
        "assistant-deposit-payment": presentation("assistant-deposit-payment",
            "action-request-deposit", "agent-delegated-assistant", "user-carla", "tdi-carla"),
        "assistant-full-fee-payment": presentation("assistant-full-fee-payment",
            "action-request-full-fee", "agent-delegated-assistant", "user-carla", "tdi-carla", "action-approval-carla"),
    }

    # ----- write -----
    for folder in ("credentials", "status-lists", "presentations", "keys"):
        (HERE / folder).mkdir(exist_ok=True)
        for old in (HERE / folder).glob("*.json"):
            old.unlink()

    def write(path, obj):
        path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

    for i, (name, cred) in enumerate(creds.items(), 1):
        write(HERE / "credentials" / f"{i:02d}-{name}.json", cred)
    for sl in (sl_registry, sl_carla):
        write(HERE / "status-lists" / (sl.url.split("://", 1)[1].replace("/", "_") + ".json"), sl.credential())
    for name, vp in vps.items():
        write(HERE / "presentations" / f"{name}.json", vp)
    keys = [owner, idp, registry, carla, assistant]
    write(HERE / "keys" / "public-keys.json",
          [{"publicKeyId": k.kid, "publicKeyJwk": k.jwk, "publicKeyDigest": k.digest} for k in keys])
    print(f"{len(creds)} credentials, 2 status lists, {len(vps)} presentations, {len(keys)} public keys")


if __name__ == "__main__":
    main()
