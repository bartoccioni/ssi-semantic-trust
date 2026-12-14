# AgentNet example credentials
The Verifiable Credentials implementing the [AI Agentic Ecosystem Trust Architecture Document](../../topics/tad-example-agentic-ecosystem.MD) (AgentNet). All the parties, domains and keys are fictional.

The scenario: Alice delegates a travel agent to organise a trip (spending limit 2000 EUR); the travel agent sub-delegates a hotel-booking agent (800 EUR); the hotel agent buys a 650 EUR room from StayWell Hotels, which, being above 500 EUR, requires Alice's PurchaseAuthorisation (rule R3).

```mermaid
flowchart LR
  OWN["Trust Scope Owner<br/>(Governance Authority)"] -- "09 TrustScope<br/>01-08 TDIs + TIPs" --> PROV["Providers:<br/>QTSP, Member IdP, Agent IdP,<br/>Membership Office, Certification Office"]
  PROV -- "17 PrincipalPartyCredential" --> ALICE["Alice<br/>Principal Person"]
  ALICE -- "23 AgentPartyCredential<br/>2000 EUR" --> TRAVEL["Travel agent"]
  TRAVEL -- "24 AgentPartyCredential<br/>800 EUR" --> HOTEL["Hotel agent"]
  PROV -- "13 MembershipPartyCredential" --> STAY["StayWell Hotels"]
  STAY -- "25 OfferCredential<br/>650 EUR" --> HOTEL
  ALICE -- "26 PurchaseAuthorisation" --> OFFER(("Offer"))
  HOTEL -- "presentation" --> SETTLE["Settlement Service"]
```

## Files

| Folder | Content |
|---|---|
| [`credentials/`](credentials) | The 26 credentials, numbered in chain-of-trust order |
| [`status-lists/`](status-lists) | The 5 Bitstring Status List credentials referenced by the revocable credentials (nothing revoked) |
| [`presentations/`](presentations) | The Verifiable Presentation sent by the hotel agent to the Settlement Service |
| [`keys/`](keys) | The public keys (JWK) of all the parties and their `publicKeyDigest` |
| [`contexts/`](contexts) | The AgentNet JSON-LD context (`https://trust.agentnet.example/context.jsonld`) |
| [`generate.py`](generate.py) | Generates all the files |
| [`validate.py`](validate.py) | Validates all the files |

| # | Credential | Issuer | Implements |
|---|---|---|---|
| 01-05 | TrustedDigitalIdentity of the providers | Trust Scope Owner (bootstrap) | Who: Trust Scope Owner |
| 06-08 | TrustedIdentityProvider of the QTSP, Member IdP, Agent IdP | Trust Scope Owner | Who: Trusted Identity Providers |
| 09 | TrustScope | Trust Scope Owner | Scope, `hasScopePolicy` R1-R7 |
| 10 | TrustRelation to PartnerNet | Trust Scope Owner | Trust Relations |
| 11-14 | TrustedDigitalIdentity and MembershipPartyCredential of StayWell and Wayfinder Labs | Member IdP, Membership Office | Member Organisations |
| 15 | AgentConformanceCredential of Wayfinder Agent 2.1.0 | Certification Office | Integrate the Model |
| 16-17 | TrustedDigitalIdentity and PrincipalPartyCredential of Alice | QTSP, Membership Office | Principal Person |
| 18-19 | TrustedDigitalIdentity and LegalRepresentativePartyCredential of Bob | QTSP, StayWell (delegation) | Legal Representative |
| 20-22 | TrustedDigitalIdentity of the travel, hotel and anonymous agents | Agent IdP | Certified and Anonymous Agents |
| 23-24 | AgentPartyCredential of the travel and hotel agents | Alice, travel agent (delegation) | Delegation |
| 25 | OfferCredential | StayWell | Integrate the Model |
| 26 | PurchaseAuthorisation | Alice | Assertions, rule R3 |

## Conventions
- **Unsecured**: the files are VC Data Model 2.0 documents without proof. In a real deployment each one is secured with VC-JOSE-COSE (SD-JWT for the private credentials), and the presentation embeds them as `EnvelopedVerifiableCredential`.
- **Contexts**: credentials use the VC v2 context, the [sem-trust context](../../jsonld/sem-trust-context.jsonld) (`https://w3id.org/sem-trust/v1/context.jsonld`) and the AgentNet context.
- **Links**: a reference (`holderIdentity`, `trustScope`, `parentPartyCredential`, `humanIdentity`, ...) is the `id` of the referenced credential. Public credentials have an `https` id; private ones (persons, agents) have a `urn:uuid` id and are resolved against the credentials of the same presentation.
- **Digests**: `parentPartyCredentialDigest` and `digestSRI` are the SRI sha384 digest of the canonical JSON of the referenced credential (keys sorted, no whitespace); `publicKeyDigest` is the SRI sha384 digest of the RFC 7638 thumbprint input of the public JWK. The digests of the terms, the evaluation report and the agent software are computed on placeholder content.
- **Keys**: all the keys are derived from public seeds (see `generate.py`): they are for this example only.

## Run
```
python3 generate.py   # regenerate all the files (deterministic)
python3 validate.py   # JSON-LD, LinkML and trust-chain checks (needs rdflib, jsonschema, linkml, network for the VC v2 context)
```
The validator checks that every term is defined by the contexts and every document expands as JSON-LD, that every credential subject conforms to the [sem-trust LinkML model](../../linkml/sem-trust.yaml), and the trust chain: links, key bindings, issuers, revocation status, delegation rules (digest, holder = issuer, `delegatable`, subset of values, validity, `spendingLimit`, `autonomyLevel`, `mandate`) and the AgentNet rules R1, R2, R3, R4 and R7.

**Model finding**: in the LinkML model, TrustScope, TrustedIdentityProvider, Party and TrustRelation have no identifier, so the slots referencing them (`trustScope`, `parentPartyCredential`, `trustedIdentityProviders`, `trustorScope`, `trustedScope`) can only be inlined objects, while the documentation and these credentials use resolvable links. The validator reports these slots without validating them.
