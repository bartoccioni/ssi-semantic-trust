# Trust Architecture Document - Organisation example
This is a complete example of a **Trust Architecture Document** written following the [guideline](ssi-trust-architecture.MD), for the [Organisation](digital-identities.MD#organisation) kind of Scope. The organisation (*ACME Corp*), its domain (`acme.example`) and all the identifiers are fictional.

## Scope

| Item | Value |
|---|---|
| Scope name | ACME Internal IAA |
| Scope description | Identification, Authentication and Authorisation of ACME employees, contractors and internal services when accessing ACME internal applications |
| Kind of Scope | Organisation |
| TrustScope credential | `https://acme.example/trust/trust-scope` |
| Governance | The ACME Security Office operates the Scope. Changes to this TAD are approved by the IAA Board and published as a new version of the TrustScope credential |
| TAD version and date | 1.0, 2026-12-11 |

## Who

### Trust Scope Owner

| Item | Value |
|---|---|
| Owner | ACME Corp |
| DID / `publicKeyId` | `did:web:acme.example`, `did:web:acme.example#owner-key-1` |
| Controller kind | Human (key stored in an HSM, every signature requires a 2-of-3 approval of the Security Office officers) |
| Trust Anchor distribution | The digest of `owner-key-1` is pinned in the configuration of every ACME Verifier. The DID Document published at `https://acme.example/.well-known/did.json` is only used to resolve the key, never to trust it |

### Trusted Identity Providers

| Provider | `trustedIssuer` | `providerType` | Trust `level` | `kind` / `endpoint` | Party Types onboarded |
|---|---|---|---|---|---|
| ACME Workforce IdP | `did:web:acme.example:workforce-idp#key-1` | SSI | Scoped | API, `https://acme.example/trust/workforce-idp/trusted-list` | Employee, Contractor |
| ACME Platform IdP | `did:web:acme.example:platform-idp#key-1` | SSI | Scoped | API, `https://acme.example/trust/platform-idp/trusted-list` | Internal Service |

The Workforce IdP onboards a person only after an in-person identity check, binding the key of the wallet installed on the ACME-managed device (multi-factor authenticated).

### Party Types

| Party Type | Role in the Scope | Identity combination | Controller | Onboarded by | Credentials held / issued |
|---|---|---|---|---|---|
| Employee | A person employed by ACME | Scoped Human | Human | ACME Workforce IdP | Holds NaturalPersonPartyCredential; issues ExpenseReportCredential, ExpenseApproval, PolicyAcknowledgement, DataProcessingConsent |
| Contractor | A person working for ACME under a time-limited contract | Scoped Human | Human | ACME Workforce IdP | Holds ContractorPartyCredential; issues PolicyAcknowledgement, DataProcessingConsent |
| Internal Service | An ACME application or API calling other ACME services | Scoped Machine | Machine | ACME Platform IdP | Holds ServicePartyCredential |

### Semantic Identity Providers

| Provider | `publicKeyId` | Credential types issued | Issued to Party Types | Status mechanism |
|---|---|---|---|---|
| ACME HR Department | `did:web:acme.example:hr#key-1` | NaturalPersonPartyCredential, ContractorPartyCredential | Employee, Contractor | Bitstring Status List at `https://acme.example/hr/status/1` |
| ACME IT Operations | `did:web:acme.example:it#key-1` | ServicePartyCredential | Internal Service | Bitstring Status List at `https://acme.example/it/status/1` |

### Verifiers

| Verifier | Accepted credentials | Accepted Party Types | Purpose of the verification |
|---|---|---|---|
| Intranet portal | NaturalPersonPartyCredential, ContractorPartyCredential | Employee, Contractor | Access to the intranet, filtered by Role |
| Expense application | NaturalPersonPartyCredential, ExpenseReportCredential, ExpenseApproval | Employee | Submission and approval of expense reports |
| Internal API gateway | ServicePartyCredential | Internal Service | Service-to-service authentication |

## What
The core types of the [sem-trust model](../linkml/sem-trust.yaml) are reused unchanged. The ACME vocabulary only adds the values, specialisations and entities below.

### Use and customise the Model

| Kind | Value | IRI | Description | Assignable to Party Types |
|---|---|---|---|---|
| Role | User | `https://acme.example/vocab#User` | Generic user of the internal applications | Employee, Contractor |
| Role | Manager | `https://acme.example/vocab#Manager` | Manager of a team, approves its expenses | Employee |
| Role | HR-Manager | `https://acme.example/vocab#HR-Manager` | Human Resource manager | Employee |
| Role | Admin | `https://acme.example/vocab#Admin` | Administrator of the internal applications | Employee |
| Attribute | Clearance-Internal | `https://acme.example/vocab#Clearance-Internal` | Can access internal information | Employee, Contractor, Internal Service |
| Attribute | Clearance-Confidential | `https://acme.example/vocab#Clearance-Confidential` | Can access confidential information | Employee, Internal Service |
| Permission | ApproveExpenses | `https://acme.example/vocab#ApproveExpenses` | Can approve expense reports of the own team | Employee |
| Permission | PublishIntranet | `https://acme.example/vocab#PublishIntranet` | Can publish content on the intranet | Employee |

### PartyCredential specialisations

| Specialisation | Additional attributes (type, mandatory) | Issued by | Held by Party Type | Public / Private | Delegatable |
|---|---|---|---|---|---|
| NaturalPersonPartyCredential | `givenName`: String, Yes; `surname`: String, Yes; `employeeNumber`: String, Yes; `department`: String, No | ACME HR Department | Employee | Private | Yes, only when it contains the Manager role (see [Delegation](#delegation)) |
| ContractorPartyCredential | `givenName`: String, Yes; `surname`: String, Yes; `company`: String, Yes; `contractEnd`: Date, Yes | ACME HR Department | Contractor | Private | No |
| ServicePartyCredential | `baseURL`: URI, Yes | ACME IT Operations | Internal Service | Public | No |

### Assertions specialisations

| Specialisation | `assertionType` | Target type | Issued by Party Types | Revocable |
|---|---|---|---|---|
| ExpenseApproval | Signature | ExpenseReportCredential | Employee with the Manager role and the ApproveExpenses permission | No |
| PolicyAcknowledgement | Acknowledge | ACME Code of Conduct document | Employee, Contractor | No |
| DataProcessingConsent | Consent | ACME employee privacy notice | Employee, Contractor | Yes |

### Integrate the Model
**ExpenseReportCredential**: a new credential type representing an expense report, issued by the Employee who submits it and used as the target of the ExpenseApproval assertions.

| Attribute | Type | Mandatory | Comment |
|---|---|---|---|
| `submitter` | TrustedDigitalIdentity | Yes | A link to the Strongly Bound TrustedDigitalIdentity of the submitting Employee, who must also be the issuer |
| `amount` | Decimal | Yes | Total amount of the report |
| `currency` | String | Yes | ISO 4217 currency code |
| `costCentre` | String | Yes | Cost centre to be charged |
| `receipts` | URI[] | No | Links to the receipts, each with its `digestSRI` |

### Vocabularies and Schemas

| Artefact | Kind | URI | Version |
|---|---|---|---|
| sem-trust core model | Vocabulary (RDFS/OWL) | `https://w3id.org/sem-trust/v1/` | v1 |
| ACME IAA vocabulary | Vocabulary (RDFS/OWL) | `https://acme.example/trust/vocab.ttl` | 1.0 |
| ACME IAA shapes | Schema (SHACL) | `https://acme.example/trust/shapes.ttl` | 1.0 |
| ACME IAA context | JSON-LD Context | `https://acme.example/trust/context.jsonld` | 1.0 |

## How

### Rules and Constraints
The rules use the [sem-trust ODRL profile](../odrl/sem-trust-odrl-profile.ttl) and the ACME profile `https://acme.example/trust/odrl-profile`, which extends it with one left operand:

```turtle
@prefix odrl: <http://www.w3.org/ns/odrl/2/> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix acme: <https://acme.example/trust/odrl-profile#> .

<https://acme.example/trust/odrl-profile>
    a owl:Ontology ;
    owl:imports <https://w3id.org/sem-trust/v1/odrl-profile> .

acme:issuerIsSubmitter
    a odrl:LeftOperand ;
    skos:prefLabel "issuer is submitter"@en ;
    skos:definition "True when the issuer of the evaluated ExpenseApproval is the `submitter` of its target ExpenseReportCredential."@en ;
    rdfs:range xsd:boolean .
```

| Rule | Description | Applies to (Party Types / credentials) | Published in | Enforced by | ODRL policy `uid` |
|---|---|---|---|---|---|
| R1 | The holder of a person credential must be a Human onboarded by the Workforce IdP | NaturalPersonPartyCredential, ContractorPartyCredential | TrustScope.hasScopePolicy | ACME HR Department (`issue`) | `https://acme.example/trust/policy/r1` |
| R2 | The holder of a ServicePartyCredential must be a Machine onboarded by the Platform IdP | ServicePartyCredential | TrustScope.hasScopePolicy | ACME IT Operations (`issue`) | `https://acme.example/trust/policy/r2` |
| R3 | An ExpenseApproval is valid only if its issuer holds the Manager role and the ApproveExpenses permission, and is not the submitter of the report | ExpenseApproval | TrustScope.hasScopePolicy | Expense application (`present`) | `https://acme.example/trust/policy/r3` |
| R4 | A ContractorPartyCredential is active only until its `contractEnd` | ContractorPartyCredential | Credential hasPolicy | All Verifiers (`present`) | `https://acme.example/trust/policy/r4` |
| R5 | Only the Manager role can be delegated, once (see [Delegation](#delegation)) | NaturalPersonPartyCredential | TrustScope.hasScopePolicy | Delegating Manager's wallet and all Verifiers (`delegate`, `present`) | `https://acme.example/trust/policy/r5` |

Rule R3 expressed in ODRL:
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld",
    { "acme": "https://acme.example/trust/odrl-profile#" }
  ],
  "@type": "Set",
  "uid": "https://acme.example/trust/policy/r3",
  "profile": "https://acme.example/trust/odrl-profile",
  "permission": [
    {
      "target": "https://acme.example/vocab#ExpenseApproval",
      "action": "present",
      "constraint": [
        {
          "leftOperand": "identityRoles",
          "operator": "isAnyOf",
          "rightOperand": ["https://acme.example/vocab#Manager"]
        },
        {
          "leftOperand": "identityPermissions",
          "operator": "isAnyOf",
          "rightOperand": ["https://acme.example/vocab#ApproveExpenses"]
        }
      ]
    }
  ],
  "prohibition": [
    {
      "target": "https://acme.example/vocab#ExpenseApproval",
      "action": "present",
      "constraint": [
        {
          "leftOperand": "acme:issuerIsSubmitter",
          "operator": "eq",
          "rightOperand": true
        }
      ]
    }
  ]
}
```

### Delegation

| Item | Value |
|---|---|
| Delegation allowed | Yes |
| Delegatable specialisations | NaturalPersonPartyCredential containing the Manager role |
| Maximum chain length | 1 (a delegated credential cannot be delegated again: its `delegatable` is always `false`) |
| Additional constraints | Only the Manager role and the ApproveExpenses permission can be delegated; the delegate must be an Employee; the delegated credential is valid for at most 30 days |

Example: a Manager going on holiday issues, with the key of their own wallet, a NaturalPersonPartyCredential to a deputy, containing the Manager role and the ApproveExpenses permission, with `parentPartyCredential` and `parentPartyCredentialDigest` pointing to the Manager's own credential.

### Verification Procedure
The [default procedure](ssi-trust-architecture.MD#verification-procedure) applies, with one addition: when verifying an ExpenseApproval, the Expense application also resolves the target ExpenseReportCredential, checks its `digestSRI` and evaluates rule R3 against the PartyCredential presented by the approver together with the assertion (the profile's evaluation context).

## Technical Details

| Item | Value |
|---|---|
| DID methods / X.509 profiles | `did:web` for the Owner, the providers and the Internal Services; `did:key` for the Employee and Contractor wallets. No X.509 certificates |
| Credential securing mechanism | VC-JOSE-COSE (JOSE, ES256). SD-JWT for NaturalPersonPartyCredential and ContractorPartyCredential to enable selective disclosure |
| Status mechanism | Bitstring Status List, status lists refreshed every 5 minutes |
| Trusted lists | Generic Trusted List REST API (`kind` API), one endpoint per Trusted Identity Provider (see [Trusted Identity Providers](#trusted-identity-providers)) |
| Key rotation | Owner key: every 3 years, with a key ceremony; provider keys: every year; wallet keys: on device replacement, with a new TrustedDigitalIdentity credential |
| Validity periods | TrustedDigitalIdentity: 1 year; NaturalPersonPartyCredential: 1 year; ContractorPartyCredential: until `contractEnd`; ServicePartyCredential: 90 days; delegated credentials: at most 30 days; Assertions: no expiry |

## Trust Relations
Not applicable: the ACME Internal IAA Scope does not federate with other Scopes. Partners access ACME applications as Contractors.

## Security Considerations
- **Owner key compromise**: the Security Office revokes `owner-key-1`, generates a new key in a key ceremony and distributes its digest to all Verifiers out of band (configuration update). The TrustScope, TrustedIdentityProvider and the providers' TrustedDigitalIdentity credentials are reissued with the new key. Party credentials remain valid, because the providers' keys are not affected.
- **Provider removal**: the provider is removed from a new version of the TrustScope credential and its trusted list endpoint stops confirming its identities. All the credentials it issued fail steps 2 or 3 of the verification and are reissued by the remaining providers.
- **PII protection**: NaturalPersonPartyCredential and ContractorPartyCredential are private (not published, without a resolvable `id`), stored only in the holder's wallet, and presented with SD-JWT selective disclosure, so that, for example, the Intranet portal only receives the roles and not the employee number.
