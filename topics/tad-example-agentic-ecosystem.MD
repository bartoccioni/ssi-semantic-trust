# Trust Architecture Document - AI Agentic Ecosystem example
This is a complete example of a **Trust Architecture Document** written following the [guideline](ssi-trust-architecture.MD), for an [Ecosystem](digital-identities.MD#generic-ecosystem) of AI agents acting on behalf of persons and organisations. The ecosystem (*AgentNet*), its domains (`agentnet.example`, `partnernet.example`) and all the identifiers are fictional.

It shows how the Semantic Model handles the trust problems specific to AI agents:
- **Anonymous and Machine identities**: agents are Machine (or Anonymous) cryptographic identities, never Human;
- **acting "on behalf of"**: an agent receives its powers through a [delegation chain](#delegation) that always starts from a Human;
- **human in the loop**: high-impact actions require an [Assertion](#assertions-specialisations) issued by a Human;
- **kill switch**: every agent credential is short-lived and revocable by its principal at any time.

The Verifiable Credentials implementing this TAD, with a generator and a validator, are in [examples/agentnet](../examples/agentnet/README.md).

## Scope

| Item | Value |
|---|---|
| Scope name | AgentNet |
| Scope description | An ecosystem where AI agents, acting on behalf of persons and organisations, discover, negotiate and purchase digital services offered by other members' agents |
| Kind of Scope | Ecosystem |
| TrustScope credential | `https://trust.agentnet.example/trust-scope` |
| Governance | The AgentNet Governance Authority, an association of the Member Organisations, operates the Scope. Changes to this TAD are approved by the members' assembly and published as a new version of the TrustScope credential |
| TAD version and date | 1.0, 2026-12-11 |

## Who

### Trust Scope Owner

| Item | Value |
|---|---|
| Owner | AgentNet Governance Authority |
| DID / `publicKeyId` | `did:web:trust.agentnet.example`, `did:web:trust.agentnet.example#owner-key-1` |
| Controller kind | Human (key stored in an HSM, every signature requires a 3-of-5 approval of the board members) |
| Trust Anchor distribution | The digest of `owner-key-1` is published in the signed AgentNet Rulebook and embedded in the AgentNet reference agent SDK. The DID Document is only used to resolve the key, never to trust it |

### Trusted Identity Providers

| Provider | `trustedIssuer` | `providerType` | Trust `level` | `kind` / `endpoint` | Party Types onboarded |
|---|---|---|---|---|---|
| Example Qualified TSP | `did:web:qtsp.example#key-1` | Both | Qualified | OTHER (EU Trusted Lists), `https://ec.europa.eu/tools/lotl/eu-lotl.xml` | Principal Person, Legal Representative |
| AgentNet Member IdP | `did:web:trust.agentnet.example:member-idp#key-1` | SSI | Scoped | API, `https://trust.agentnet.example/member-idp/trusted-list` | Member Organisation |
| AgentNet Agent IdP | `did:web:trust.agentnet.example:agent-idp#key-1` | SSI | Scoped | API, `https://trust.agentnet.example/agent-idp/trusted-list` | Certified Agent, Anonymous Agent |

The Agent IdP issues a TrustedDigitalIdentity with `controller` **Machine** only to agents whose key is generated inside an attested runtime (Trusted Execution Environment) running a software release covered by a valid [AgentConformanceCredential](#integrate-the-model). Any other agent can self-register and receives a TrustedDigitalIdentity with `controller` **Anonymous**.

### Party Types

| Party Type | Role in the Scope | Identity combination | Controller | Onboarded by | Credentials held / issued |
|---|---|---|---|---|---|
| Principal Person | A natural person using agents to buy services | eIDAS Trusted Human | Human | Example Qualified TSP | Holds PrincipalPartyCredential; issues AgentPartyCredential (delegation), PurchaseAuthorisation, ContractSignature, AgentDisclosureAcknowledgement |
| Member Organisation | A legal person member of AgentNet, buying and/or selling services | Scoped Machine | Machine | AgentNet Member IdP | Holds MembershipPartyCredential; issues LegalRepresentativePartyCredential (delegation), OfferCredential |
| Legal Representative | A natural person entitled to act for a Member Organisation | eIDAS Trusted Human | Human | Example Qualified TSP | Holds LegalRepresentativePartyCredential; issues AgentPartyCredential (delegation), PurchaseAuthorisation, ContractSignature |
| Certified Agent | An AI agent running a certified software release in an attested runtime | Scoped Machine | Machine | AgentNet Agent IdP | Holds AgentPartyCredential; issues AgentPartyCredential (sub-delegation), OfferCredential (when acting for a seller) |
| Anonymous Agent | Any other AI agent, e.g. a crawler or a prospective member's agent | Scoped Anonymous | Anonymous | AgentNet Agent IdP | Holds only its TrustedDigitalIdentity |

### Semantic Identity Providers

| Provider | `publicKeyId` | Credential types issued | Issued to Party Types | Status mechanism |
|---|---|---|---|---|
| AgentNet Membership Office | `did:web:trust.agentnet.example:membership#key-1` | MembershipPartyCredential, PrincipalPartyCredential | Member Organisation, Principal Person | Bitstring Status List at `https://trust.agentnet.example/membership/status/1` |
| AgentNet Certification Office | `did:web:trust.agentnet.example:certification#key-1` | AgentConformanceCredential | Member Organisation (as agent software provider) | Bitstring Status List at `https://trust.agentnet.example/certification/status/1` |

AgentPartyCredentials and LegalRepresentativePartyCredentials are not issued by a Semantic Identity Provider: they are issued by delegation (see [Delegation](#delegation)), and their status lists are kept by the delegating party's wallet.

### Verifiers

| Verifier | Accepted credentials | Accepted Party Types | Purpose of the verification |
|---|---|---|---|
| AgentNet Catalogue | TrustedDigitalIdentity (any controller), MembershipPartyCredential | All | Read access to the public catalogue for everybody; publication of offers for Sellers |
| Member service endpoints | AgentPartyCredential (with its delegation chain), MembershipPartyCredential, OfferCredential | Certified Agent, Member Organisation | Negotiation and delivery of services between agents |
| AgentNet Settlement Service | AgentPartyCredential, OfferCredential, PurchaseAuthorisation, ContractSignature | Certified Agent, Principal Person, Legal Representative | Execution of purchases and payments |

## What
The core types of the [sem-trust model](../linkml/sem-trust.yaml) are reused unchanged. The AgentNet vocabulary only adds the values, specialisations and entities below.

### Use and customise the Model

| Kind | Value | IRI | Description | Assignable to Party Types |
|---|---|---|---|---|
| Role | Buyer | `https://agentnet.example/vocab#Buyer` | Can buy services | Principal Person, Member Organisation, Legal Representative, Certified Agent |
| Role | Seller | `https://agentnet.example/vocab#Seller` | Can sell services | Member Organisation, Legal Representative, Certified Agent |
| Attribute | Jurisdiction-EU | `https://agentnet.example/vocab#Jurisdiction-EU` | The party operates under EU law | All except Anonymous Agent |
| Permission | Discover | `https://agentnet.example/vocab#Discover` | Can query the catalogue and the member endpoints | All except Anonymous Agent |
| Permission | Negotiate | `https://agentnet.example/vocab#Negotiate` | Can request quotes and negotiate offers | Principal Person, Legal Representative, Certified Agent, Member Organisation |
| Permission | Purchase | `https://agentnet.example/vocab#Purchase` | Can accept offers and trigger payments | Principal Person, Legal Representative, Certified Agent |
| Permission | PublishOffer | `https://agentnet.example/vocab#PublishOffer` | Can publish offers in the catalogue | Member Organisation, Certified Agent |

Since a delegating party must hold a superset of the attributes, roles and permissions it delegates, every value that an agent can receive is also assignable to the persons and organisations it acts for. The autonomy of an agent is therefore not an identity attribute (no principal could hold it) but the dedicated `autonomyLevel` claim of the AgentPartyCredential, whose values are defined in the AgentNet vocabulary:

| Autonomy level | IRI | Description |
|---|---|---|
| Autonomy-Assist | `https://agentnet.example/vocab#Autonomy-Assist` | The agent proposes, every action is confirmed by the principal |
| Autonomy-Bounded | `https://agentnet.example/vocab#Autonomy-Bounded` | The agent acts alone within its mandate and spending limit |

### PartyCredential specialisations

| Specialisation | Additional attributes (type, mandatory) | Issued by | Held by Party Type | Public / Private | Delegatable |
|---|---|---|---|---|---|
| MembershipPartyCredential | `legalName`: String, Yes; `organizationIdentifier`: String, Yes | AgentNet Membership Office | Member Organisation | Public | Yes, only to Legal Representatives |
| PrincipalPartyCredential | `pseudonym`: String, Yes (pairwise, the real name is never disclosed in AgentNet) | AgentNet Membership Office | Principal Person | Private | Yes, only to Certified Agents |
| LegalRepresentativePartyCredential | `givenName`: String, Yes; `surname`: String, Yes; `mandate`: String, Yes | Member Organisation (delegation) | Legal Representative | Private | Yes, only to Certified Agents |
| AgentPartyCredential | `mandate`: String, Yes; `spendingLimit`: Decimal, No; `currency`: String, No; `autonomyLevel`: IRI, Yes; `agentSoftware`: URI, Yes (link to its AgentConformanceCredential) | Principal Person, Legal Representative, Certified Agent (delegation) | Certified Agent | Private | Yes, only to Certified Agents (sub-agents) |

### Assertions specialisations

| Specialisation | `assertionType` | Target type | Issued by Party Types | Revocable |
|---|---|---|---|---|
| PurchaseAuthorisation | Permission | OfferCredential | Principal Person, Legal Representative | Yes, until the purchase is settled |
| ContractSignature | Signature | OfferCredential (framework agreements) | Principal Person, Legal Representative | No |
| AgentDisclosureAcknowledgement | Acknowledge | AgentNet AI disclosure terms (agents act autonomously and counterparties may be AI agents) | Principal Person, Legal Representative | No |

### Integrate the Model
**AgentConformanceCredential**: a new credential type attesting that a release of an agent software passed the AgentNet conformance and safety evaluation. It is issued by the Certification Office to the Member Organisation providing the software, and checked by the Agent IdP before onboarding an agent and by the Verifiers through the `agentSoftware` link.

| Attribute | Type | Mandatory | Comment |
|---|---|---|---|
| `softwareName` | String | Yes | Name of the agent software |
| `version` | String | Yes | Released version |
| `codeDigest` | String | Yes | Digest (SRI format) of the released artefact, matched against the runtime attestation of the agent |
| `conformanceLevel` | String | Yes | Highest `autonomyLevel` the release is certified for (`Autonomy-Assist` or `Autonomy-Bounded`) |
| `evaluationReport` | URI | No | Link to the evaluation report, with its `digestSRI` |

**OfferCredential**: a new credential type representing a binding offer, issued by a Seller (Member Organisation or its Certified Agent) and used as the target of the PurchaseAuthorisation and ContractSignature assertions.

| Attribute | Type | Mandatory | Comment |
|---|---|---|---|
| `seller` | URI | Yes | The MembershipPartyCredential of the selling Member Organisation |
| `description` | String | Yes | Description of the service offered |
| `price` | Decimal | Yes | Total price |
| `currency` | String | Yes | ISO 4217 currency code |
| `terms` | URI | Yes | Link to the terms and conditions, with their `digestSRI` |

### Vocabularies and Schemas

| Artefact | Kind | URI | Version |
|---|---|---|---|
| sem-trust core model | Vocabulary (RDFS/OWL) | `https://w3id.org/sem-trust/v1/` | v1 |
| AgentNet vocabulary | Vocabulary (RDFS/OWL) | `https://trust.agentnet.example/vocab.ttl` | 1.0 |
| AgentNet shapes | Schema (SHACL) | `https://trust.agentnet.example/shapes.ttl` | 1.0 |
| AgentNet context | JSON-LD Context | `https://trust.agentnet.example/context.jsonld` | 1.0 |

## How

### Rules and Constraints
The rules use the [sem-trust ODRL profile](../odrl/sem-trust-odrl-profile.ttl) and the AgentNet profile `https://trust.agentnet.example/odrl-profile`, which extends it with one action and three left operands:

```turtle
@prefix odrl: <http://www.w3.org/ns/odrl/2/> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix stp:  <https://w3id.org/sem-trust/v1/odrl-profile#> .
@prefix an:   <https://trust.agentnet.example/odrl-profile#> .

<https://trust.agentnet.example/odrl-profile>
    a owl:Ontology ;
    owl:imports <https://w3id.org/sem-trust/v1/odrl-profile> .

an:purchase
    a odrl:Action ;
    odrl:includedIn stp:present ;
    skos:prefLabel "purchase"@en ;
    skos:definition "Presenting an accepted OfferCredential to the Settlement Service to execute the purchase."@en .

an:rootDelegatorController
    a odrl:LeftOperand ;
    skos:prefLabel "root delegator controller"@en ;
    skos:definition "The `controller` of the issuer of the first AgentPartyCredential in the delegation chain, i.e. the party that first delegated to an agent. Right operand: one of \"Anonymous\", \"Human\", \"Machine\"."@en ;
    rdfs:range xsd:string .

an:withinMandate
    a odrl:LeftOperand ;
    skos:prefLabel "within mandate"@en ;
    skos:definition "True when the offer is covered by the `mandate` and does not exceed the `spendingLimit` of every AgentPartyCredential in the delegation chain."@en ;
    rdfs:range xsd:boolean .

an:orderAmount
    a odrl:LeftOperand ;
    skos:prefLabel "order amount"@en ;
    skos:definition "The `price` of the OfferCredential being purchased, converted to EUR."@en ;
    rdfs:range xsd:decimal .
```

| Rule | Description | Applies to (Party Types / credentials) | Published in | Enforced by | ODRL policy `uid` |
|---|---|---|---|---|---|
| R1 | Every agent delegation chain starts from a Human and is at most 3 links long | AgentPartyCredential | TrustScope.hasScopePolicy | All Verifiers (`present`) | `https://trust.agentnet.example/policy/r1` |
| R2 | The holder of an AgentPartyCredential is a Machine onboarded by the Agent IdP | AgentPartyCredential | TrustScope.hasScopePolicy | Delegating wallets (`delegate`), all Verifiers (`present`) | `https://trust.agentnet.example/policy/r2` |
| R3 | A purchase is executed only within the agent's mandate, and above 500 EUR only with a PurchaseAuthorisation of the principal | OfferCredential | TrustScope.hasScopePolicy | Settlement Service (`purchase`) | `https://trust.agentnet.example/policy/r3` |
| R4 | The holder of a PrincipalPartyCredential or LegalRepresentativePartyCredential is a Qualified Human | PrincipalPartyCredential, LegalRepresentativePartyCredential | TrustScope.hasScopePolicy | AgentNet Membership Office, delegating Member Organisations (`issue`, `delegate`) | `https://trust.agentnet.example/policy/r4` |
| R5 | Anonymous Agents can only read the public catalogue | TrustedDigitalIdentity | TrustScope.hasScopePolicy | AgentNet Catalogue, Member service endpoints (`present`) | `https://trust.agentnet.example/policy/r5` |
| R6 | Only parties with the Seller role and the PublishOffer permission can publish offers | OfferCredential | TrustScope.hasScopePolicy | AgentNet Catalogue (`present`) | `https://trust.agentnet.example/policy/r6` |
| R7 | An AgentPartyCredential with `autonomyLevel` Autonomy-Bounded requires a software certified for it | AgentPartyCredential | TrustScope.hasScopePolicy | All Verifiers (`present`) | `https://trust.agentnet.example/policy/r7` |

Rule R1 expressed in ODRL:
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld",
    { "an": "https://trust.agentnet.example/odrl-profile#" }
  ],
  "@type": "Set",
  "uid": "https://trust.agentnet.example/policy/r1",
  "profile": "https://trust.agentnet.example/odrl-profile",
  "permission": [
    {
      "target": "https://agentnet.example/vocab#AgentPartyCredential",
      "action": "present",
      "constraint": [
        {
          "leftOperand": "an:rootDelegatorController",
          "operator": "eq",
          "rightOperand": "Human"
        },
        {
          "leftOperand": "delegationDepth",
          "operator": "lteq",
          "rightOperand": 3
        }
      ]
    }
  ]
}
```

Rule R3 expressed in ODRL, where the human authorisation is a **duty** that applies only above the threshold:
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld",
    { "an": "https://trust.agentnet.example/odrl-profile#" }
  ],
  "@type": "Set",
  "uid": "https://trust.agentnet.example/policy/r3",
  "profile": "https://trust.agentnet.example/odrl-profile",
  "permission": [
    {
      "target": "https://agentnet.example/vocab#OfferCredential",
      "action": "an:purchase",
      "constraint": [
        {
          "leftOperand": "an:withinMandate",
          "operator": "eq",
          "rightOperand": true
        }
      ],
      "duty": [
        {
          "action": "obtainConsent",
          "constraint": [
            {
              "leftOperand": "an:orderAmount",
              "operator": "gt",
              "rightOperand": 500
            }
          ]
        }
      ]
    }
  ]
}
```
In AgentNet, `obtainConsent` is fulfilled by presenting a PurchaseAuthorisation assertion that targets the same OfferCredential (same `digestSRI`) and is issued by the Human at the root of the agent's delegation chain.

### Delegation

| Item | Value |
|---|---|
| Delegation allowed | Yes |
| Delegatable specialisations | MembershipPartyCredential (to Legal Representatives), PrincipalPartyCredential and LegalRepresentativePartyCredential (to Certified Agents), AgentPartyCredential (to Certified Agents, i.e. sub-agents) |
| Maximum chain length | 3: Member Organisation → Legal Representative → Certified Agent → sub-agent, or Principal Person → Certified Agent → sub-agent |
| Additional constraints | The first delegation to an agent is issued by a Human (R1); a child AgentPartyCredential cannot extend the `mandate`, raise the `spendingLimit`, or raise the `autonomyLevel` of its parent; an AgentPartyCredential is valid for at most 30 days and never beyond its parent |

Example: Alice (Principal Person) asks her travel agent to organise a trip. From her wallet she issues an AgentPartyCredential to the travel agent with the Buyer role, the Discover, Negotiate and Purchase permissions, `autonomyLevel` Autonomy-Bounded, a `mandate` "travel services for the trip of 2027-03" and a `spendingLimit` of 2000 EUR. The travel agent sub-delegates to a specialised hotel-booking agent a credential with the same mandate and a `spendingLimit` of 800 EUR. A 650 EUR hotel offer can be purchased by the hotel agent only after Alice issues a PurchaseAuthorisation on it (R3), while a 120 EUR train ticket is purchased by the travel agent autonomously.

### Verification Procedure
The [default procedure](ssi-trust-architecture.MD#verification-procedure) applies, with these additions:
1. For an AgentPartyCredential, the Verifier also resolves the AgentConformanceCredential linked by `agentSoftware`, checks that it is not revoked, and that its `codeDigest` is the one attested in the agent's TrustedDigitalIdentity.
2. The Verifier walks the whole delegation chain (step 6 of the default procedure) to evaluate R1 and the additional delegation constraints, and to identify the root Human.
3. The Settlement Service evaluates R3, resolving the target OfferCredential and checking its `digestSRI` against the one of the PurchaseAuthorisation.

## Technical Details

| Item | Value |
|---|---|
| DID methods / X.509 profiles | `did:web` for the Governance Authority, the providers and the Member Organisations; `did:key` for agents (one key per deployment, generated in the TEE) and for the wallets of persons; eIDAS qualified certificates for Principal Persons and Legal Representatives |
| Credential securing mechanism | VC-JOSE-COSE (JOSE, ES256). SD-JWT for PrincipalPartyCredential, LegalRepresentativePartyCredential and AgentPartyCredential, so that an agent discloses only the claims needed for each interaction |
| Status mechanism | Bitstring Status List. Lists for AgentPartyCredentials are refreshed every minute, to make revocation an effective kill switch |
| Trusted lists | EU Trusted Lists for the Qualified TSP; Generic Trusted List REST API (`kind` API) for the AgentNet IdPs |
| Key rotation | Owner key: every 3 years, with a key ceremony; provider keys: every year; agent keys: at every deployment, with a new TrustedDigitalIdentity and new AgentPartyCredentials |
| Validity periods | MembershipPartyCredential and PrincipalPartyCredential: 1 year; LegalRepresentativePartyCredential: as its `mandate`, at most 1 year; AgentPartyCredential: at most 30 days; AgentConformanceCredential: 1 year per release; OfferCredential: as stated in the offer |

## Trust Relations
AgentNet extends a selective, monodirectional trust to *PartnerNet*, another agentic ecosystem: PartnerNet agents can discover and negotiate in AgentNet, but cannot purchase until a bilateral settlement agreement is in place.

| Trusted Scope | TrustScope credential | Direction | Policies (`hasPolicy`) | Mappings (`trusted` → `translated`) |
|---|---|---|---|---|
| PartnerNet | `https://trust.partnernet.example/trust-scope` | Monodirectional (AgentNet trusts PartnerNet) | `https://trust.agentnet.example/policy/partnernet` (only `present` of the mapped credentials, never `an:purchase`) | `https://partnernet.example/vocab#DelegatedAgentCredential` → `https://agentnet.example/vocab#AgentPartyCredential`; `https://partnernet.example/vocab#Browse` → `https://agentnet.example/vocab#Discover`; `https://partnernet.example/vocab#Quote` → `https://agentnet.example/vocab#Negotiate` |

## Security Considerations
- **Owner key compromise**: the board revokes `owner-key-1`, generates a new key in a key ceremony and publishes its digest in a new signed version of the Rulebook and of the reference SDK. The TrustScope, TrustedIdentityProvider and the providers' TrustedDigitalIdentity credentials are reissued with the new key; Party credentials remain valid.
- **Compromised or misbehaving agent** (e.g. prompt injection, stolen key, runaway behaviour): the principal revokes the AgentPartyCredential from the wallet (effective within one minute through the status list) and the Agent IdP revokes the agent's TrustedDigitalIdentity. The damage is bounded by the `mandate`, the `spendingLimit`, the 30-day validity and the human PurchaseAuthorisation above 500 EUR. Revoking a credential in the chain invalidates all the sub-delegations below it.
- **Vulnerable agent software**: the Certification Office revokes the AgentConformanceCredential of the release, so that all the agents running it fail the [verification](#verification-procedure) until they are redeployed with a fixed release.
- **Provider removal**: the provider is removed from a new version of the TrustScope credential and its trusted list endpoint stops confirming its identities; all the credentials depending on it fail the verification and are reissued.
- **Privacy**: Principal Persons are known in AgentNet only by a pairwise `pseudonym`; agents disclose, via SD-JWT, only the claims needed for each interaction. The real identity of a person is disclosed only when they sign a ContractSignature with their qualified identity.
- **AI transparency**: since agents can never hold a Human TrustedDigitalIdentity, every counterparty can tell from the `controller` whether it is interacting with a human or with an AI agent, which supports transparency obligations such as those of the EU AI Act.
