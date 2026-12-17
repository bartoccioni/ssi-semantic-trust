# Trust Architecture Document
This section defines the guidelines to write a **Trust Architecture Document** (TAD): a concise and understandable description of the **Architecture of Trust** implemented by one **Trust Scope**. At its core, a TAD uses the [Semantic Model](semantic-model.MD) to describe:

- [**Who**](#who) is involved
- [**What**](#what) is the subject
- [**How**](#how) it is done

and complements them with the [**Scope**](#scope) definition, the [**Technical Details**](#technical-details), the optional [**Trust Relations**](#trust-relations) and the [**Security Considerations**](#security-considerations).

The following diagram shows the three core sections and how they relate: the **Who** lists all the involved actors (parties) issuing/holding/verifying the credentials that build the chain of trust, the **What** defines the semantic domain those credentials are expressed in, and the **How** constrains [who](#who) can do [what](#what) in that domain.

```mermaid
flowchart TB
  subgraph WHO["WHO: the actors of the Trust Scope"]
    direction TB
    OWN["<b>Trust Scope Owner</b><br/>Trust Anchor"]
    TIP["<b>Trusted Identity Providers</b>"]
    SIP["<b>Semantic Identity Providers</b>"]
    TYPES["<b>Party Types</b><br/>role in the scope + cryptographic/trusted<br/>identity combination"]
    PARTY["<b>Parties</b><br/>persons, services, organisations, members"]
    VER["<b>Verifiers</b><br/>Relying Parties"]
  end

  subgraph WHAT["WHAT: the semantic domain"]
    direction TB
    SM["<b>Semantic Model</b>"]
    VS["Vocabularies (RDFS/OWL)<br/>Schemas (SHACL)"]
    USE["Use and customise the Model<br/>Attributes, Roles, Permissions"]
    INT["Integrate the Model<br/>unforeseen IAA entities"]
    PCS["PartyCredential specialisations"]
    AS["Assertion specialisations"]
  end

  subgraph HOW["HOW: who does what"]
    RC["<b>Rules and Constraints</b><br/>ODRL policies + scope profile"]
  end

  OWN -- "TrustedDigitalIdentity +<br/>TrustedIdentityProvider credentials" --> TIP
  OWN -- "TrustedDigitalIdentity credentials" --> SIP
  OWN -- "declares" --> TYPES
  OWN -- "defines" --> SM
  OWN -- "TrustScope credential<br/>references" --> VS
  OWN -- "TrustScope.hasScopePolicy" --> RC

  TIP -- "TrustedDigitalIdentity credentials" --> PARTY
  TYPES -. "classify" .-> PARTY
  SIP -- "PartyCredentials" --> PARTY
  TIP -- "enforce when issuing" --> RC
  SIP -- "enforce when issuing" --> RC
  PARTY -- "presents credentials" --> VER
  VER -- "verifies" --> RC

  SM -- "formalised as" --> VS
  SM --> USE
  SM --> INT
  SM --> PCS
  SM --> AS
  PARTY -- "issue Assertions" --> AS

  RC -. "expressed over" .-> SM

  classDef who fill:#e3f2fd,stroke:#1565c0,color:#0d1b2a
  classDef what fill:#e8f5e9,stroke:#2e7d32,color:#0d1b2a
  classDef how fill:#fff3e0,stroke:#e65100,color:#0d1b2a
  class OWN,TIP,SIP,TYPES,PARTY,VER who
  class SM,VS,USE,INT,PCS,AS what
  class RC how
```

## How to use this guideline
A TAD is written by filling in, in the order below, every section of this guideline. Each section states:
- its **Purpose**;
- its **Required content**, using the [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) keywords: **MUST** items are mandatory for the TAD to be complete, **SHOULD** items can be omitted only giving a reason, **MAY** items are optional;
- a **Template**, where `<...>` are placeholders to be replaced. Add one table row per item.

A section that does not apply to the Trust Scope is kept and filled in with "Not applicable" and the reason, so that a reader can tell an omission from a deliberate choice.

Three complete examples, written for fictional Scopes, are available:
- [Organisation example](tad-example-organisation.MD): employees, contractors and internal services of a company;
- [AI Agentic Ecosystem example](tad-example-agentic-ecosystem.MD): AI agents acting on behalf of persons and organisations, with delegation chains, human-in-the-loop authorisations and a federation with another ecosystem;
- [Least-privilege AI Agents example](tad-example-delegated-agents.MD): a minimal ecosystem with one Trusted Identity Provider, one Semantic Identity Provider, human users and AI agents with minimal permissions, to whom users delegate a subset of their own permissions when needed.

## Scope
**Purpose**: identify the Trust Scope and its governance, as described in [The Scope - all layers together](digital-identities.MD#the-scope---all-layers-together).

**Required content**
- The Scope name and description (the `scopeDescription` of the [TrustScope](semantic-model.MD#trust-scope) credential) **MUST** be given.
- The resolvable link to the published **TrustScope** credential **MUST** be given.
- The governance (who operates the Scope, how changes to this TAD are decided and published) **SHOULD** be described.

**Template**

| Item | Value |
|---|---|
| Scope name | `<name>` |
| Scope description | `<scopeDescription>` |
| Kind of Scope | `<Organisation / Ecosystem / Data space / other>` |
| TrustScope credential | `<resolvable URI>` |
| Governance | `<who decides, how changes are published>` |
| TAD version and date | `<version>`, `<date>` |

## Who
The **Who** section describes all the Actors involved in the Trust Scope, starting from the **Owner**, who establishes both **Identity and Semantic Providers**, up to all the **Parties** and the **Verifiers**.

### Trust Scope Owner
**Purpose**: identify the [Cryptographic Digital Identity](digital-identities.MD#cryptographic-identity-layer) that represents the ["Trust Anchor"](https://en.wikipedia.org/wiki/Trust_anchor) (precisely as intended in cryptography) of the Trust Scope. The Owner not only has full control over the Scope, but is also the **starting point** of its "chain of trust". The **Trust Scope Owner** defines the semantic model specialisation described in the [**What**](#what) section and selects both the [Trusted Identity Providers](#trusted-identity-providers) and the [Semantic Identity Providers](#semantic-identity-providers) by issuing the following credentials:

- [TrustedDigitalIdentity](semantic-model.MD#trusted-digital-identity) credentials for all the selected [Trusted Identity Providers](#trusted-identity-providers) and [Semantic Identity Providers](#semantic-identity-providers). In this case the Owner acts as the bootstrap **Trusted Identity Provider** of the Scope since, being the Trust Anchor, its identity is trusted by definition.
- [TrustedIdentityProvider](semantic-model.MD#trusted-identity-provider) credentials for all the [Trusted Identity Providers](#trusted-identity-providers).
- The [TrustScope](semantic-model.MD#trust-scope) credential that contains all the information defining the **Trust Scope** itself, including the list of [Trusted Identity Providers](#trusted-identity-providers) and [Semantic Identity Providers](#semantic-identity-providers) (as `trustedIssuers`) and the scope-wide [Rules](#rules-and-constraints) (as `hasScopePolicy`).

**Required content**
- The Owner's identity (DID and `publicKeyId`) **MUST** be given.
- How verifiers obtain and trust the Owner's public key out of band (it cannot be proven by another credential) **MUST** be described.
- The `controller` kind of the Owner's keypair **SHOULD** be stated.

**Template**

| Item | Value |
|---|---|
| Owner | `<legal name of the owning entity>` |
| DID / `publicKeyId` | `<did>`, `<verification method URI>` |
| Controller kind | `<Anonymous / Human / Machine>` |
| Trust Anchor distribution | `<how verifiers obtain and pin the Owner key, e.g. well-known URL, trusted list, configuration>` |

### Trusted Identity Providers
**Purpose**: list the one or more [Trusted Digital Identities](semantic-model.MD#trusted-digital-identity) that guarantee the trustworthiness of the **Parties** at the cryptographic level, by issuing them [TrustedDigitalIdentity](semantic-model.MD#trusted-digital-identity) credentials stating their `controller` kind and the provider's `level`, especially when the "Human in the Loop" is mandatory. They correspond to the `trustedIdentityProviders` of the TrustScope credential.

**Required content**
- Each provider **MUST** be listed with all the attributes of its [TrustedIdentityProvider](semantic-model.MD#trusted-identity-provider) credential.
- The [Party Types](#party-types) each provider is entitled to onboard **MUST** be stated.

**Template**

| Provider | `trustedIssuer` | `providerType` | Trust `level` | `kind` / `endpoint` | Party Types onboarded |
|---|---|---|---|---|---|
| `<name>` | `<publicKeyId>` | `<PKI / SSI / Both>` | `<Scoped / Standard / Qualified>` | `<API / OCSP / TRAIN / EBSI / OTHER>`, `<URI>` | `<Party Types>` |

### Party Types
**Purpose**: list all the allowed **Party Types**, describing the role each one plays in the **Trust Scope** together with its [cryptographic and trusted identity layers combination](digital-identities.MD#cryptographic-and-trusted-identity-layers-combined), clearly stating when the `controller` is **Human**.

**Required content**
- Each Party Type **MUST** state its role, its identity layers combination and the provider that onboards it.
- Each Party Type **MUST** state the credentials (PartyCredential specialisations, Assertions) it holds or issues, as defined in the [**What**](#what) section.

**Template**

| Party Type | Role in the Scope | Identity combination | Controller | Onboarded by | Credentials held / issued |
|---|---|---|---|---|---|
| `<name>` | `<description>` | `<e.g. Scoped Machine, eIDAS Trusted Human>` | `<Anonymous / Human / Machine>` | `<Trusted Identity Provider>` | `<credential types>` |

### Semantic Identity Providers
**Purpose**: list the one or more [Trusted Digital Identities](semantic-model.MD#trusted-digital-identity), selected by the **Trust Scope Owner**, entitled to issue, suspend and revoke the semantic model credentials defined in the [**What**](#what) section, applying the scope-wide **rules** defined in the [**How**](#how) section when issuing them. They correspond to the `trustedIssuers` of the TrustScope credential.

**Required content**
- Each provider **MUST** be listed with its `publicKeyId` and the credential types it is entitled to issue.
- The status mechanism used for suspension/revocation **MUST** be stated.

**Template**

| Provider | `publicKeyId` | Credential types issued | Issued to Party Types | Status mechanism |
|---|---|---|---|---|
| `<name>` | `<verification method URI>` | `<credential types>` | `<Party Types>` | `<e.g. Bitstring Status List at URI>` |

### Verifiers
**Purpose**: list the **Verifiers** (Relying Parties) that accept the credentials of the Scope and verify them following the [Verification Procedure](#verification-procedure).

**Required content**
- Each kind of Verifier **MUST** state which credentials and Party Types it accepts.
- Verifiers belonging to other Scopes **SHOULD** be listed in the [Trust Relations](#trust-relations) section.

**Template**

| Verifier | Accepted credentials | Accepted Party Types | Purpose of the verification |
|---|---|---|---|
| `<name / kind of service>` | `<credential types>` | `<Party Types>` | `<e.g. access to the catalogue>` |

## What
The **What** section establishes how the [**Semantic Model**](semantic-model.MD) is used in the **Domain** of the **Trust Scope** and how it is integrated to cover unforeseen use cases. Concretely, it is the ontology of the semantic model translated into the vocabularies and schemas used to check all the Verifiable Credentials issued within the context of the **Trust Scope**. The core types of the model (`TrustScope`, `TrustedIdentityProvider`, `TrustedDigitalIdentity`, `PartyCredential`, `Assertion`, `TrustRelation`) are reused from the [sem-trust model](../linkml/sem-trust.yaml) and **MUST NOT** be redefined: this section only defines the values, specialisations and new entities that are specific to the Scope.

### Use and customise the Model
**Purpose**: formalise the IAA scope by listing all the foreseen **Attributes**, **Roles** and **Permissions** (the values of the `identityAttributes`, `identityRoles` and `identityPermissions` of [PartyCredential](semantic-model.MD#party-credential)) that will be used in the **Trust Scope**.

**Required content**
- Every Attribute, Role and Permission value **MUST** be listed with its description and the Party Types it can be assigned to.
- Each value **SHOULD** be identified by an IRI defined in the Scope vocabulary.

**Template**

| Kind | Value | IRI | Description | Assignable to Party Types |
|---|---|---|---|---|
| `<Attribute / Role / Permission>` | `<value>` | `<IRI>` | `<description>` | `<Party Types>` |

### PartyCredential specialisations
**Purpose**: when a [Semantic Identity Provider](#semantic-identity-providers) needs different specialisations of PartyCredential to identify different types of Party (organisations, users, members, participants, etc.), define them here (see [examples](semantic-model-in-action.MD#party-credential-specialisation-examples)).

**Required content**
- Each specialisation **MUST** state its additional attributes, its issuer, its holder Party Type, whether it is public or private, and whether it is `delegatable`.

**Template**

| Specialisation | Additional attributes (type, mandatory) | Issued by | Held by Party Type | Public / Private | Delegatable |
|---|---|---|---|---|---|
| `<name>` | `<attribute: type, Yes/No>` | `<Semantic Identity Provider>` | `<Party Type>` | `<Public / Private>` | `<Yes / No>` |

### Assertions specialisations
**Purpose**: define the [Assertion](semantic-model.MD#assertion) specialisations to be used by Parties (signatures, consents, permissions, etc.).

**Required content**
- Each specialisation **MUST** state its `assertionType`, the type of target it refers to, the Party Types allowed to issue it and whether it is revocable.

**Template**

| Specialisation | `assertionType` | Target type | Issued by Party Types | Revocable |
|---|---|---|---|---|
| `<name>` | `<Signature / Consent / Permission / Acceptance / Acknowledge>` | `<e.g. contract VC>` | `<Party Types (controller Human)>` | `<Yes / No>` |

### Integrate the Model
**Purpose**: define all the unforeseen IAA entities (new credential types not covered by the specialisations above) to be added to the standard Model and used in the **Trust Scope**.

**Required content**
- Each new entity **MUST** be described with its attributes, issuer, holder and purpose, using the same template as the [Semantic Model](semantic-model.MD) entities.

### Vocabularies and Schemas
**Purpose**: list the published artefacts that formalise this section and are referenced by the TrustScope credential.

**Required content**
- The URIs of the vocabularies (RDFS/OWL), of the schemas (SHACL shapes) and of the JSON-LD Contexts **MUST** be given.

**Template**

| Artefact | Kind | URI | Version |
|---|---|---|---|
| `<name>` | `<Vocabulary (RDFS/OWL) / Schema (SHACL) / JSON-LD Context>` | `<URI>` | `<version>` |

## How
The **How** section describes the **Rules** and **Constraints** that the Trust Scope Owner wants to enforce on all the Party Types identified in the [**Who**](#who) section when acting in the context of the **Semantic Domain** defined in the [**What**](#what) section: it basically defines **who does what**.

### Rules and Constraints
**Purpose**: express the rules that define **Who** does **What**, using ODRL policies. The policies use the [**sem-trust ODRL profile**](../odrl/sem-trust-odrl-profile.ttl) (`https://w3id.org/sem-trust/v1/odrl-profile`), which defines the actions and left operands needed to reason over the Semantic Model:

| Term | Kind | Meaning |
|---|---|---|
| `issue` | Action | Issuing a credential of the target type, evaluated by the issuers |
| `delegate` | Action | Issuing a child PartyCredential from the target credential (a kind of `issue`) |
| `present` | Action | Presenting a credential of the target type, evaluated by the Verifiers |
| `holderIdentityController` / `issuerController` | Left operand | The `controller` of the TrustedDigitalIdentity referenced by `holderIdentity` / of the issuer (`Anonymous`, `Human`, `Machine`) |
| `holderIdentityTrustLevel` / `issuerTrustLevel` | Left operand | The `level` of the TrustedDigitalIdentity referenced by `holderIdentity` / of the issuer (`Scoped`, `Standard`, `Qualified`) |
| `holderIdentityProvider` | Left operand | The Trusted Identity Provider that issued the TrustedDigitalIdentity referenced by `holderIdentity` |
| `identityAttributes` / `identityRoles` / `identityPermissions` | Left operand | The values of the PartyCredential in the evaluation context (IRIs of the Scope vocabulary) |
| `delegationDepth` | Left operand | The number of `parentPartyCredential` links (0 = not delegated) |
| `assertionType` | Left operand | The `assertionType` of the Assertion in the evaluation context |

A policy is always evaluated on one credential, whose type is the policy `target`: the *holder* is identified by its `holderIdentity` (or by the `humanIdentity` for an Assertion), and the identity values are those of the PartyCredential itself or, for an Assertion, of the PartyCredential presented together with it by its issuer. The terms can be used without prefix by adding the [profile JSON-LD context](../odrl/sem-trust-odrl-context.jsonld) (`https://w3id.org/sem-trust/v1/odrl-context.jsonld`) after the ODRL one.

For example, the rule "The holder of a PartyCredential must be a human" becomes:
```json
{
  "@context": [
    "http://www.w3.org/ns/odrl.jsonld",
    "https://w3id.org/sem-trust/v1/odrl-context.jsonld"
  ],
  "@type": "Set",
  "uid": "https://example.org/policy/human-party",
  "profile": "https://w3id.org/sem-trust/v1/odrl-profile",
  "permission": [
    {
      "target": "https://w3id.org/sem-trust/v1/Party",
      "action": "issue",
      "constraint": [
        {
          "leftOperand": "holderIdentityController",
          "operator": "eq",
          "rightOperand": "Human"
        }
      ]
    }
  ]
}
```
A Trust Scope that needs further terms defines its own profile, extending the sem-trust one (see the [example](tad-example-organisation.MD#rules-and-constraints)).

Rules can be published in two places:
- Rules published in `TrustScope.hasScopePolicy` are valid **scope-wide**, for all the credentials of the Scope.
- Rules embedded in a credential's `hasPolicy` (`PartyCredential` or `TrustRelation`) are valid only for that credential, in the scope in which it is presented.

Wherever a rule is published, its **action** states who enforces it: rules on `issue` and `delegate` are enforced by the **Semantic Identity Providers** and the **Trusted Identity Providers** when issuing credentials, rules on `present` are enforced by any **Verifier**.

**Required content**
- Every rule **MUST** be listed with where it is published and who enforces it.
- The URI of the ODRL profile(s) used **MUST** be given; terms not defined by the sem-trust profile **MUST** be defined in a Scope profile extending it.

**Template**

| Rule | Description | Applies to (Party Types / credentials) | Published in | Enforced by | ODRL policy `uid` |
|---|---|---|---|---|---|
| `<id>` | `<description>` | `<Party Types / credential types>` | `<TrustScope.hasScopePolicy / credential hasPolicy>` | `<issuers / Verifiers>` | `<URI>` |

### Delegation
**Purpose**: state whether and how [delegation](semantic-model.MD#party-credential) is allowed in the Scope.

**Required content**
- Whether delegation is allowed, and for which PartyCredential specialisations, **MUST** be stated.
- The maximum length of a delegation chain **SHOULD** be stated.
- The general delegation rules of the model always apply: the parent credential has `delegatable` set to `true`, it is a superset of the `identityAttributes`, `identityRoles` and `identityPermissions` of the child, and its `holderIdentity` matches the `issuer` of the child.

**Template**

| Item | Value |
|---|---|
| Delegation allowed | `<Yes / No>` |
| Delegatable specialisations | `<PartyCredential specialisations>` |
| Maximum chain length | `<n>` |
| Additional constraints | `<e.g. only Human controllers can delegate>` |

### Verification Procedure
**Purpose**: describe how a Verifier establishes trust in a credential of the Scope. The default procedure is listed below; a TAD **MUST** state any additional step or deviation.

1. Verify the proof, the validity period and the `credentialStatus` of the presented credential, and the holder's Proof of Possession in the Verifiable Presentation.
2. Resolve the issuer's **TrustedDigitalIdentity** credential, check that the `publicKeyDigest` matches the signing key (Strongly Bound), and that it was issued by one of the `trustedIdentityProviders` of the TrustScope, checking that provider's trusted list (`kind` / `endpoint`).
3. Check that the issuer is entitled to issue the credential, and that the TrustScope is signed by the Trust Scope Owner whose key is the pinned [Trust Anchor](#trust-scope-owner):
   - for a PartyCredential without `parentPartyCredential`, the issuer is one of the `trustedIssuers` of the TrustScope;
   - for a delegated PartyCredential, the issuer is the holder identified by the `holderIdentity` of the parent credential (see step 6);
   - for an Assertion, the `humanIdentity` of the issuer has `controller` **Human**, and the issuer holds a valid PartyCredential of the Scope (verified with this same procedure) satisfying the applicable rules.
4. Validate the credential against the Scope [schemas](#vocabularies-and-schemas).
5. Evaluate the `hasScopePolicy` of the TrustScope and the `hasPolicy` of the credential.
6. If a `parentPartyCredential` is present, check its `parentPartyCredentialDigest` and the [delegation rules](#delegation), and repeat the procedure on the parent credential.

## Technical Details
**Purpose**: describe the technical choices that make the architecture implementable, i.e. how, and if, each semantic information can be issued/verified in real time.

**Required content**
- The DID methods and/or X.509 profiles used **MUST** be stated.
- The credential securing mechanism (e.g. [VC-JOSE-COSE](https://www.w3.org/TR/vc-jose-cose/), Data Integrity) **MUST** be stated.
- The status mechanism and the trusted list implementations **MUST** be stated.
- The key rotation and credential validity periods **SHOULD** be stated.

**Template**

| Item | Value |
|---|---|
| DID methods / X.509 profiles | `<e.g. did:web, did:key, eIDAS qualified certificates>` |
| Credential securing mechanism | `<e.g. JOSE, COSE, SD-JWT, Data Integrity>` |
| Status mechanism | `<e.g. Bitstring Status List>` |
| Trusted lists | `<kind and endpoint per provider>` |
| Key rotation | `<policy>` |
| Validity periods | `<per credential type>` |

## Trust Relations
**Purpose** (optional section): describe the [TrustRelation](semantic-model.MD#trust-relation) credentials issued by the Trust Scope Owner to extend the trust of this Scope to other Scopes. If the Scope does not federate with other Scopes, state "Not applicable".

**Required content**
- Each relation **MUST** state the trusted Scope, its policies and its mappings.

**Template**

| Trusted Scope | TrustScope credential | Direction | Policies (`hasPolicy`) | Mappings (`trusted` → `translated`) |
|---|---|---|---|---|
| `<name>` | `<URI>` | `<monodirectional / bidirectional>` | `<policy uid>` | `<trusted type/claim> → <own type/claim>` |

## Security Considerations
**Purpose**: describe how the Scope handles the failure of its trust elements.

**Required content**
- The procedure in case the Trust Scope Owner key is lost or compromised **MUST** be described, since it invalidates the whole chain of trust.
- The procedure to remove a Trusted Identity Provider or a Semantic Identity Provider, and its effect on the credentials it issued, **MUST** be described.
- How credentials containing PII are protected (private credentials, selective disclosure) **SHOULD** be described.
