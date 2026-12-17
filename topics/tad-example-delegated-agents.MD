# Trust Architecture Document - Least-privilege AI Agents example
This is a complete example of a **Trust Architecture Document** written following the [guideline](ssi-trust-architecture.MD), for a minimal [Ecosystem](digital-identities.MD#generic-ecosystem) in which human users and their AI agents access online services. The ecosystem (*TaskMesh*), its domains (`taskmesh.example`) and all the identifiers are fictional.

Compared with the [AI Agentic Ecosystem example](tad-example-agentic-ecosystem.MD), this Scope has the smallest possible set of actors: **one** Trusted Identity Provider, **one** Semantic Identity Provider and **two** Party Types. It shows how the Semantic Model implements the **principle of least privilege** for AI agents:
- **minimal by default**: every agent receives from the Scope only a baseline credential with the single `Discover` permission;
- **just-in-time delegation**: when a task requires it, a Human User delegates to the agent a **subset** of their own permissions, limited in time and purpose;
- **no sub-delegation**: an agent can never pass its powers on to another agent;
- **human in the loop**: high-impact actions require an [Assertion](#assertions-specialisations) issued by the delegating Human User.

The Verifiable Credentials implementing this TAD, with a generator and a validator, are in [examples/taskmesh](../examples/taskmesh/README.md).

## Scope

| Item | Value |
|---|---|
| Scope name | TaskMesh |
| Scope description | An ecosystem where human users, directly or through their AI agents, access the services (documents, calendars, payments) offered by TaskMesh service providers. Agents act with minimal permissions unless a user delegates part of their own permissions for a specific task |
| Kind of Scope | Ecosystem |
| TrustScope credential | `https://trust.taskmesh.example/trust-scope` |
| Governance | The TaskMesh Foundation operates the Scope. Changes to this TAD are approved by the Foundation board after a public consultation of the service providers and published as a new version of the TrustScope credential |
| TAD version and date | 1.0, 2026-12-17 |

## Who
Service providers are not Party Types of the Scope: they only act as [Verifiers](#verifiers), authenticating themselves to users and agents through their own TLS/X.509 certificates.

### Trust Scope Owner

| Item | Value |
|---|---|
| Owner | TaskMesh Foundation |
| DID / `publicKeyId` | `did:web:trust.taskmesh.example`, `did:web:trust.taskmesh.example#owner-key-1` |
| Controller kind | Human (key stored in an HSM, every signature requires a 2-of-3 approval of the board members) |
| Trust Anchor distribution | The digest of `owner-key-1` is published in the signed TaskMesh Rulebook and embedded in the TaskMesh verifier library used by the service providers. The DID Document is only used to resolve the key, never to trust it |

### Trusted Identity Providers

| Provider | `trustedIssuer` | `providerType` | Trust `level` | `kind` / `endpoint` | Party Types onboarded |
|---|---|---|---|---|---|
| TaskMesh Identity Provider | `did:web:trust.taskmesh.example:idp#key-1` | SSI | Standard | API, `https://trust.taskmesh.example/idp/trusted-list` | Human User, AI Agent |

The single provider onboards both Party Types, and the `controller` of the TrustedDigitalIdentity it issues is what tells them apart:
- a **Human User** receives a TrustedDigitalIdentity with `controller` **Human** after an identity proofing based on a national eID (level of assurance *substantial*), binding the key of the user's wallet;
- an **AI Agent** receives a TrustedDigitalIdentity with `controller` **Machine** only when its key is generated inside an attested runtime and the registration request is signed by an onboarded Human User, who becomes its *operator*. Agents can never receive a Human TrustedDigitalIdentity.

### Party Types

| Party Type | Role in the Scope | Identity combination | Controller | Onboarded by | Credentials held / issued |
|---|---|---|---|---|---|
| Human User | A natural person using the TaskMesh services, directly or through one or more AI agents they operate | Standard Human | Human | TaskMesh Identity Provider | Holds UserPartyCredential; issues delegated AgentPartyCredential, ActionApproval, AgentTermsAcknowledgement |
| AI Agent | A software agent acting for the Human User who operates it | Standard Machine | Machine | TaskMesh Identity Provider | Holds baseline AgentPartyCredential and, when needed, delegated AgentPartyCredentials; issues ActionRequestCredential |

### Semantic Identity Providers

| Provider | `publicKeyId` | Credential types issued | Issued to Party Types | Status mechanism |
|---|---|---|---|---|
| TaskMesh Registry | `did:web:trust.taskmesh.example:registry#key-1` | UserPartyCredential, baseline AgentPartyCredential | Human User, AI Agent | Bitstring Status List at `https://trust.taskmesh.example/registry/status/1` |

Delegated AgentPartyCredentials are not issued by the Registry: they are issued by the Human Users through [delegation](#delegation), and their status list is kept by the user's wallet.

### Verifiers

| Verifier | Accepted credentials | Accepted Party Types | Purpose of the verification |
|---|---|---|---|
| TaskMesh Service Directory | UserPartyCredential, AgentPartyCredential (baseline or delegated) | Human User, AI Agent | Discovery of the services and of their APIs |
| Service provider APIs | UserPartyCredential, delegated AgentPartyCredential (with its parent), ActionRequestCredential, ActionApproval | Human User, AI Agent | Access to the user's data and execution of actions, filtered by Permission |
| TaskMesh Payment Gateway | UserPartyCredential, delegated AgentPartyCredential (with its parent), ActionRequestCredential, ActionApproval | Human User, AI Agent | Execution of payments |

## What
The core types of the [sem-trust model](../linkml/sem-trust.yaml) are reused unchanged. The TaskMesh vocabulary only adds the values, specialisations and entities below.

### Use and customise the Model

| Kind | Value | IRI | Description | Assignable to Party Types |
|---|---|---|---|---|
| Role | Member | `https://taskmesh.example/vocab#Member` | A registered user of the TaskMesh services | Human User, AI Agent (delegated only) |
| Attribute | Adult | `https://taskmesh.example/vocab#Adult` | The user is of age, as verified during the identity proofing | Human User, AI Agent (delegated only) |
| Permission | Discover | `https://taskmesh.example/vocab#Discover` | Can query the Service Directory | Human User, AI Agent |
| Permission | ReadData | `https://taskmesh.example/vocab#ReadData` | Can read the user's data held by a service | Human User, AI Agent (delegated only) |
| Permission | WriteData | `https://taskmesh.example/vocab#WriteData` | Can create and modify the user's data held by a service | Human User, AI Agent (delegated only) |
| Permission | ShareData | `https://taskmesh.example/vocab#ShareData` | Can share the user's data with third parties | Human User, AI Agent (delegated only) |
| Permission | Pay | `https://taskmesh.example/vocab#Pay` | Can trigger payments through the Payment Gateway | Human User, AI Agent (delegated only) |
| Permission | ManageAccount | `https://taskmesh.example/vocab#ManageAccount` | Can change the account settings, register agents and revoke delegations | Human User |

`Discover` is the only value an agent receives from the Registry; every other value can reach an agent only through a delegated credential, which by the general delegation rules is always a subset of the delegating user's values. `ManageAccount` is never delegatable ([R5](#rules-and-constraints)), so that an agent can never widen or prolong its own powers.

### PartyCredential specialisations

| Specialisation | Additional attributes (type, mandatory) | Issued by | Held by Party Type | Public / Private | Delegatable |
|---|---|---|---|---|---|
| UserPartyCredential | `accountId`: String, Yes (pseudonymous, the real name is never disclosed in TaskMesh); `displayName`: String, No | TaskMesh Registry | Human User | Private | Yes, only to AI Agents |
| AgentPartyCredential | `operator`: String, Yes (the `accountId` of the responsible Human User); `agentSoftware`: String, Yes (name and version of the agent software); `task`: String, Yes when delegated (purpose of the delegation, e.g. "book a dentist appointment in January"); `spendingLimit`: Decimal, No; `currency`: String, No | TaskMesh Registry (baseline), Human User (delegated) | AI Agent | Private | No |

The AgentPartyCredential has two forms, told apart by the `delegationDepth`:
- **baseline** (depth 0): issued by the Registry when the agent is onboarded, valid as long as the agent's TrustedDigitalIdentity, containing only the `Discover` permission and no Role or Attribute;
- **delegated** (depth 1): issued by the `operator` user from their wallet, with the UserPartyCredential as `parentPartyCredential`, containing the subset of the user's values needed for the `task`, and valid at most 24 hours.

### Assertions specialisations

| Specialisation | `assertionType` | Target type | Issued by Party Types | Revocable |
|---|---|---|---|---|
| ActionApproval | Permission | ActionRequestCredential | Human User (the one who issued the delegated AgentPartyCredential) | Yes, until the action is executed |
| AgentTermsAcknowledgement | Acknowledge | TaskMesh AI agent terms (the user is accountable for the actions of the agents they operate) | Human User | No |

### Integrate the Model
**ActionRequestCredential**: a new credential type describing a single high-impact action an agent asks to perform. It is issued by the AI Agent, presented to the delegating user to obtain an ActionApproval, and then presented to the service together with the approval.

| Attribute | Type | Mandatory | Comment |
|---|---|---|---|
| `requestedPermission` | IRI | Yes | The Permission of the TaskMesh vocabulary the action requires (e.g. `Pay`, `ShareData`) |
| `delegation` | URI | Yes | The delegated AgentPartyCredential under which the action is requested, with its `digestSRI` |
| `service` | URI | Yes | The service that will execute the action |
| `description` | String | Yes | Human-readable description of the action, shown to the user before approving |
| `amount` | Decimal | No | Amount of a payment |
| `currency` | String | No | ISO 4217 currency code |
| `recipient` | URI | No | The third party receiving the data or the payment |

### Vocabularies and Schemas

| Artefact | Kind | URI | Version |
|---|---|---|---|
| sem-trust core model | Vocabulary (RDFS/OWL) | `https://w3id.org/sem-trust/v1/` | v1 |
| TaskMesh vocabulary | Vocabulary (RDFS/OWL) | `https://trust.taskmesh.example/vocab.ttl` | 1.0 |
| TaskMesh shapes | Schema (SHACL) | `https://trust.taskmesh.example/shapes.ttl` | 1.0 |
| TaskMesh context | JSON-LD Context | `https://trust.taskmesh.example/context.jsonld` | 1.0 |

## How

### Rules and Constraints
The rules use the [sem-trust ODRL profile](../odrl/sem-trust-odrl-profile.ttl) and the TaskMesh profile `https://trust.taskmesh.example/odrl-profile`, which extends it with one action and three left operands:

```turtle
@prefix odrl: <http://www.w3.org/ns/odrl/2/> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix stp:  <https://w3id.org/sem-trust/v1/odrl-profile#> .
@prefix tm:   <https://trust.taskmesh.example/odrl-profile#> .

<https://trust.taskmesh.example/odrl-profile>
    a owl:Ontology ;
    owl:imports <https://w3id.org/sem-trust/v1/odrl-profile> .

tm:execute
    a odrl:Action ;
    odrl:includedIn stp:present ;
    skos:prefLabel "execute"@en ;
    skos:definition "Presenting an ActionRequestCredential to a service to execute the requested action."@en .

tm:requestedPermission
    a odrl:LeftOperand ;
    skos:prefLabel "requested permission"@en ;
    skos:definition "The `requestedPermission` of the ActionRequestCredential. Right operand: Permission IRIs of the TaskMesh vocabulary."@en ;
    rdfs:range xsd:anyURI .

tm:withinDelegation
    a odrl:LeftOperand ;
    skos:prefLabel "within delegation"@en ;
    skos:definition "True when the `requestedPermission` is one of the `identityPermissions` of the delegated AgentPartyCredential linked by `delegation`, the action is covered by its `task` and its `amount` does not exceed its `spendingLimit`."@en ;
    rdfs:range xsd:boolean .

tm:actionAmount
    a odrl:LeftOperand ;
    skos:prefLabel "action amount"@en ;
    skos:definition "The `amount` of the ActionRequestCredential, converted to EUR; 0 when absent."@en ;
    rdfs:range xsd:decimal .
```

| Rule | Description | Applies to (Party Types / credentials) | Published in | Enforced by | ODRL policy `uid` |
|---|---|---|---|---|---|
| R1 | The holder of a UserPartyCredential is a Human onboarded by the TaskMesh Identity Provider | UserPartyCredential | TrustScope.hasScopePolicy | TaskMesh Registry (`issue`) | `https://trust.taskmesh.example/policy/r1` |
| R2 | A baseline AgentPartyCredential is held by a Machine and contains no Role, no Attribute and only the `Discover` permission | AgentPartyCredential (depth 0) | TrustScope.hasScopePolicy | TaskMesh Registry (`issue`), all Verifiers (`present`) | `https://trust.taskmesh.example/policy/r2` |
| R3 | Only a Human can delegate, only to a Machine, and only from a UserPartyCredential | UserPartyCredential → AgentPartyCredential | TrustScope.hasScopePolicy | User wallets (`delegate`), all Verifiers (`present`) | `https://trust.taskmesh.example/policy/r3-r5` |
| R4 | A delegated AgentPartyCredential is one link long: agents cannot sub-delegate | AgentPartyCredential | TrustScope.hasScopePolicy | All Verifiers (`present`) | `https://trust.taskmesh.example/policy/r3-r5` |
| R5 | `ManageAccount` is never contained in an AgentPartyCredential | AgentPartyCredential | TrustScope.hasScopePolicy | TaskMesh Registry, user wallets (`issue`, `delegate`), all Verifiers (`present`) | `https://trust.taskmesh.example/policy/r3-r5` |
| R6 | An agent action is executed only within its delegation; `ShareData` actions, and `Pay` actions above 50 EUR, also require an ActionApproval of the delegating user | ActionRequestCredential | TrustScope.hasScopePolicy | Service provider APIs, Payment Gateway (`execute`) | `https://trust.taskmesh.example/policy/r6` |

Rules R3, R4 and R5 expressed in ODRL as a single policy on the AgentPartyCredential: the first permission constrains the delegating user's wallet, the second constrains every Verifier.
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld"
  ],
  "@type": "Set",
  "uid": "https://trust.taskmesh.example/policy/r3-r5",
  "profile": "https://w3id.org/sem-trust/v1/odrl-profile",
  "permission": [
    {
      "target": "https://taskmesh.example/vocab#AgentPartyCredential",
      "action": "delegate",
      "constraint": [
        { "leftOperand": "issuerController", "operator": "eq", "rightOperand": "Human" },
        { "leftOperand": "holderIdentityController", "operator": "eq", "rightOperand": "Machine" },
        { "leftOperand": "delegationDepth", "operator": "eq", "rightOperand": 1 },
        {
          "leftOperand": "identityPermissions",
          "operator": "isNoneOf",
          "rightOperand": [ { "@id": "https://taskmesh.example/vocab#ManageAccount" } ]
        }
      ]
    },
    {
      "target": "https://taskmesh.example/vocab#AgentPartyCredential",
      "action": "present",
      "constraint": [
        { "leftOperand": "holderIdentityController", "operator": "eq", "rightOperand": "Machine" },
        { "leftOperand": "delegationDepth", "operator": "lteq", "rightOperand": 1 },
        {
          "leftOperand": "identityPermissions",
          "operator": "isNoneOf",
          "rightOperand": [ { "@id": "https://taskmesh.example/vocab#ManageAccount" } ]
        }
      ]
    }
  ]
}
```

Rule R2 expressed in ODRL. Since the general delegation rules already guarantee the subset, only the baseline form needs an explicit allow-list:
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld"
  ],
  "@type": "Set",
  "uid": "https://trust.taskmesh.example/policy/r2",
  "profile": "https://w3id.org/sem-trust/v1/odrl-profile",
  "prohibition": [
    {
      "target": "https://taskmesh.example/vocab#AgentPartyCredential",
      "action": "issue",
      "constraint": [
        { "leftOperand": "holderIdentityController", "operator": "neq", "rightOperand": "Machine" }
      ]
    },
    {
      "target": "https://taskmesh.example/vocab#AgentPartyCredential",
      "action": "issue",
      "constraint": [
        { "leftOperand": "delegationDepth", "operator": "eq", "rightOperand": 0 },
        {
          "leftOperand": "identityPermissions",
          "operator": "isAnyOf",
          "rightOperand": [
            { "@id": "https://taskmesh.example/vocab#ReadData" },
            { "@id": "https://taskmesh.example/vocab#WriteData" },
            { "@id": "https://taskmesh.example/vocab#ShareData" },
            { "@id": "https://taskmesh.example/vocab#Pay" },
            { "@id": "https://taskmesh.example/vocab#ManageAccount" }
          ]
        }
      ]
    },
    {
      "target": "https://taskmesh.example/vocab#AgentPartyCredential",
      "action": "issue",
      "constraint": [
        { "leftOperand": "delegationDepth", "operator": "eq", "rightOperand": 0 },
        {
          "leftOperand": "identityRoles",
          "operator": "isAnyOf",
          "rightOperand": [ { "@id": "https://taskmesh.example/vocab#Member" } ]
        }
      ]
    },
    {
      "target": "https://taskmesh.example/vocab#AgentPartyCredential",
      "action": "issue",
      "constraint": [
        { "leftOperand": "delegationDepth", "operator": "eq", "rightOperand": 0 },
        {
          "leftOperand": "identityAttributes",
          "operator": "isAnyOf",
          "rightOperand": [ { "@id": "https://taskmesh.example/vocab#Adult" } ]
        }
      ]
    }
  ]
}
```
Since `issue` includes `delegate`, the prohibitions apply to both forms: the first one to every AgentPartyCredential, the others only to the baseline one (depth 0). A Scope that adds new values to its vocabulary **MUST** add them to this prohibition.

Rule R6 expressed in ODRL, where the human approval is a **duty** that applies to `ShareData` and to payments above the threshold:
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld",
    { "tm": "https://trust.taskmesh.example/odrl-profile#" }
  ],
  "@type": "Set",
  "uid": "https://trust.taskmesh.example/policy/r6",
  "profile": "https://trust.taskmesh.example/odrl-profile",
  "permission": [
    {
      "target": "https://taskmesh.example/vocab#ActionRequestCredential",
      "action": "tm:execute",
      "constraint": [
        { "leftOperand": "tm:withinDelegation", "operator": "eq", "rightOperand": true }
      ],
      "duty": [
        {
          "action": "obtainConsent",
          "constraint": [
            {
              "or": [
                {
                  "leftOperand": "tm:requestedPermission",
                  "operator": "eq",
                  "rightOperand": { "@id": "https://taskmesh.example/vocab#ShareData" }
                },
                {
                  "and": [
                    {
                      "leftOperand": "tm:requestedPermission",
                      "operator": "eq",
                      "rightOperand": { "@id": "https://taskmesh.example/vocab#Pay" }
                    },
                    { "leftOperand": "tm:actionAmount", "operator": "gt", "rightOperand": 50 }
                  ]
                }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```
In TaskMesh, `obtainConsent` is fulfilled by presenting an ActionApproval assertion that targets the same ActionRequestCredential (same `digestSRI`) and whose `humanIdentity` is the holder of the UserPartyCredential that is the parent of the delegation.

### Delegation

| Item | Value |
|---|---|
| Delegation allowed | Yes |
| Delegatable specialisations | UserPartyCredential, only to AI Agents. AgentPartyCredential is never delegatable (`delegatable` is always `false`) |
| Maximum chain length | 1: Human User → AI Agent |
| Additional constraints | Only a Human can delegate, only to a Machine (R3); `ManageAccount` is never delegated (R5); a user delegates only to the agents they operate (the agent's `operator` is the user's `accountId`); the delegated credential states its `task`, is valid at most 24 hours and never beyond the parent; before the first delegation the user issues an AgentTermsAcknowledgement |

Delegation is **just in time**: the agent works with its baseline credential until a task requires more, then asks its operator, who reviews the request in the wallet and issues a delegated credential with only the values the task needs. When the task is completed, the agent discards the credential and the wallet revokes it.

Example: Carla (Human User) holds a UserPartyCredential with the Member role, the Adult attribute and the Discover, ReadData, WriteData, ShareData, Pay and ManageAccount permissions. Her assistant agent holds only its baseline AgentPartyCredential, so it can browse the Service Directory and find a dentist's booking service, but it cannot read Carla's calendar. To book an appointment it asks for a delegation: Carla issues a delegated AgentPartyCredential with the Member role, the ReadData, WriteData and Pay permissions, the `task` "book a dentist appointment in January", a `spendingLimit` of 100 EUR and a validity of 4 hours. The agent reads Carla's calendar, writes the appointment and pays a 30 EUR deposit autonomously. Paying the full 90 EUR fee in advance, instead, requires an ActionApproval from Carla (R6). If the clinic asks for her medical history, the agent cannot share it at all: ShareData was not delegated.

### Verification Procedure
The [default procedure](ssi-trust-architecture.MD#verification-procedure) applies, with these additions:
1. For a delegated AgentPartyCredential, the Verifier also checks that its `operator` is the `accountId` of the parent UserPartyCredential, and evaluates R3, R4 and R5.
2. For an ActionRequestCredential, the Verifier checks that its issuer is the holder of the linked `delegation`, verifies the delegation (with its parent) and evaluates R6; when an ActionApproval is required, it checks its `digestSRI` against the ActionRequestCredential and its `humanIdentity` against the holder of the parent UserPartyCredential.
3. A Verifier never grants an agent more than the `Discover` permission on the basis of the baseline AgentPartyCredential alone.

## Technical Details

| Item | Value |
|---|---|
| DID methods / X.509 profiles | `did:web` for the Foundation and the two providers; `did:key` for the wallets of the Human Users and for the agents (one key per deployment, generated in the attested runtime) |
| Credential securing mechanism | VC-JOSE-COSE (JOSE, ES256). SD-JWT for UserPartyCredential and AgentPartyCredential, so that only the claims needed for each interaction are disclosed |
| Status mechanism | Bitstring Status List. The lists of delegated AgentPartyCredentials, kept by the wallets, are refreshed every minute, so that revoking a delegation is an effective kill switch |
| Trusted lists | Generic Trusted List REST API (`kind` API) for the TaskMesh Identity Provider |
| Key rotation | Owner key: every 3 years, with a key ceremony; provider keys: every year; agent keys: at every deployment, with a new TrustedDigitalIdentity and a new baseline AgentPartyCredential |
| Validity periods | UserPartyCredential: 1 year; baseline AgentPartyCredential: as the agent's TrustedDigitalIdentity, at most 90 days; delegated AgentPartyCredential: at most 24 hours; ActionRequestCredential: at most 15 minutes |

## Trust Relations
Not applicable: TaskMesh does not federate with other Scopes. Service providers of other ecosystems can join TaskMesh as Verifiers.

## Security Considerations
- **Owner key compromise**: the board revokes `owner-key-1`, generates a new key in a key ceremony and publishes its digest in a new signed version of the Rulebook and of the verifier library. The TrustScope, the TrustedIdentityProvider and the providers' TrustedDigitalIdentity credentials are reissued with the new key; Party credentials remain valid.
- **Single provider failure**: having one Trusted Identity Provider and one Semantic Identity Provider makes each of them a single point of failure. If one is compromised, it is removed from a new version of the TrustScope credential and all the credentials depending on it fail the verification until they are reissued by its replacement; the Foundation keeps a standby provider key in a separate HSM to shorten this window.
- **Compromised or misbehaving agent** (prompt injection, stolen key, runaway behaviour): without an active delegation the agent can only use `Discover`. With one, the damage is bounded by the delegated subset, the `task`, the `spendingLimit`, the 24-hour validity and the ActionApproval required for `ShareData` and payments above 50 EUR. The user revokes the delegation from the wallet (effective within one minute) and, if needed, asks the Identity Provider to revoke the agent's TrustedDigitalIdentity. Since agents cannot sub-delegate, there is no chain below the agent to clean up.
- **Accountability**: every agent has an `operator`, and every delegation and approval is signed by a Human User, so every agent action can be traced back to the person responsible for it.
- **Privacy**: Human Users are known in TaskMesh only by a pseudonymous `accountId`; agents and users disclose, via SD-JWT, only the claims needed for each interaction.
- **AI transparency**: since agents can never hold a Human TrustedDigitalIdentity, every service can tell from the `controller` whether it is interacting with a human or with an AI agent.
