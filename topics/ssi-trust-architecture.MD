# Trust Architecture Document 
This section defines the guidelines to write the **Trust Architecture Document** and its content that basically is the description made in a very concise and understandable way of the **Architecture of Trust** implemented by one **Trust Scope**. At its core, is using the semantic model to describe the following elements:

- [**Who**](#who) is involved
- [**What**](#what) is the subject 
- [**How**](#how) is done

The following diagram shows the three sections and how they relate: the **Who** list all involved actors (parties) issuing/holding the credentials that build the chain of trust, the **What** defines the semantic domain those credentials are expressed in, and the **How** constrains [who](#who) can do [what](#what) in that domain.

```mermaid
flowchart TB
  subgraph WHO["WHO: the actors of the Trust Scope"]
    direction TB
    OWN["<b>Trust Scope Owner</b><br/>Trust Anchor"]
    TIP["<b>Trusted Identity Providers</b>"]
    SIP["<b>Semantic Identity Providers</b>"]
    TYPES["<b>Trusted Identity Types</b><br/>allowed cryptographic + trusted<br/>identity combinations"]
    PARTY["<b>Parties</b><br/>persons, services, organisations, members"]
  end

  subgraph WHAT["WHAT: the semantic domain"]
    direction TB
    SM["<b>Semantic Model</b>"]
    VS["Vocabularies (RDFS/OWL)<br/>Schemas (SHACL)"]
    USE["Use and customise the Model<br/>Attributes, Roles, Permissions"]
    EXT["Integrate the Model<br/>unforeseen IAA entities"]
    PCS["PartyCredential specialisations"]
    AS["Assertion specialisations"]
  end

  subgraph HOW["HOW: who does what"]
    RC["<b>Rules and Constraints</b><br/>ODRL policies + scope profile"]
  end

  OWN -- "TrustedDigitalIdentity +<br/>TrustedIdentityProvider credentials" --> TIP
  OWN -- "TrustedDigitalIdentity credentials" --> SIP
  OWN -- "declares" --> TYPES
  OWN -- "TrustScope credential<br/>references" --> VS
  OWN -- "defines" --> RC

  TIP -- "TrustedDigitalIdentity credentials" --> PARTY
  TYPES -. "classify" .-> PARTY
  SIP -- "PartyCredentials" --> PARTY
  OWN -- "defines" --> SM
  SIP -- "enforces" --> RC

  SM -- "formalised as" --> VS
  SM --> USE
  SM --> EXT
  SM --> PCS
  SM --> AS
  PARTY -- "issue Assertions" --> AS

  RC -- "constrain" --> PARTY
  RC -. "expressed over" .-> SM

  classDef who fill:#e3f2fd,stroke:#1565c0,color:#0d1b2a
  classDef what fill:#e8f5e9,stroke:#2e7d32,color:#0d1b2a
  classDef how fill:#fff3e0,stroke:#e65100,color:#0d1b2a
  class OWN,TIP,SIP,TYPES,PARTY who
  class SM,VS,USE,EXT,PCS,AS what
  class RC how
```

## Who
The **Who** section must describe all the involved Actors in each Trust Scope, starting from the **Owner** who establishes both **Identity and Semantic Providers** up to all the **Parties**.

### Trust Scope Owner
Is a [Cryptographic Digital Identity](digital-identities.MD#cryptographic-identity-layer) that represents the ["Trust Anchor"](https://en.wikipedia.org/wiki/Trust_anchor) (precisely as intended in cryptography) of a Trust Scope, and not only has full control over it, but is also the **starting point** of the "chain of trust" of the **Trust Scope** itself. The **Trust Scope Owner** defines the semantic model specialisation described in the [**What**](#what) section and select both [Trusted Identity Providers](#trusted-identity-providers) and [Semantic Identity Providers](#semantic-identity-providers) by issuing the following credentials:

- [TrustedDigitalIdentity](semantic-model.MD#trusted-digital-identity) credentials for all the selected [Trusted Identity Providers](#trusted-identity-providers) and [Semantic Identity Providers](#semantic-identity-providers). In this case the Owner acts as the bootstrap **Trusted Identity Provider** of the Scope, since, being the Trust Anchor, its identity is trusted by definition
- [TrustedIdentityProvider](semantic-model.MD#trusted-identity-provider) credentials for all the [Trusted Identity Providers](#trusted-identity-providers)
- [TrustScope](semantic-model.MD#trust-scope) credential that contains all information defining the **Trust Scope** itself including the list of [Trusted Identity Providers](#trusted-identity-providers) and [Semantic Identity Providers](#semantic-identity-providers).

### Trusted Identity Providers
One or more [Trusted Digital Identity](semantic-model.MD#trusted-digital-identity) that must guarantee trustworthiness of all the **Parties** at the cryptography level by issuing the [TrustedDigitalIdentity](semantic-model.MD#trusted-digital-identity) credentials and their [Party Types](#party-types), especially when the "Human in the Loop" is mandatory.

### Party Types
The list of the allowed all **Party Type** describing the role played in the **Trust Scope** and alongside their [cryptographic and trusted identity layers combination](digital-identities.MD#cryptographic-and-trusted-identity-layers-combined), clearly stating when the `controller` is **Human**

### Semantic Identity Providers
One or more [Trusted Digital Identities](semantic-model.MD#trusted-digital-identity) that are selected by the **Trust Scope Owner**, entitled to issue, suspend and revoke all semantic model credentials defined in the [**What**](#what) section and ensure the application of all the **rules** defined in the [**How**](#how) section.

## What
The **What** section establishes how the [**Semantic Model**](semantic-model.MD) is used in the **Domain** of the **Trust Scope** and how it is extended to cover unforeseen use cases. Concretely, is the ontology of the semantic model translated into vocabulary and schema used to check all the Verifiable Credentials used within the context of the **Trust Scope**, including `TrustScope`, `TrustedIdentityProvider`, and `TrustedDigitalIdentity` that are used in the [**Who**](#who) section. 

### Use and customise the Model
Here is where the IAA scope is implemented and formalised, listing all the foreseen Attributes, Roles, and Permissions that will be used in the **Trust Scope** 

### Integrate the Model
Here is where all unforeseen IAA entities can be defined and added to the standard Model to be used in the **Trust Scope** 

### PartyCredential specialisations
If a [Semantic Identity Provider](#semantic-identity-providers) needs to have different specialisations of PartyCredential to identify different types of Party, like organisations, users, members, participants, etc, here is the place where those specialisations have to be defined.

### Assertions specialisations
Here is where the assertion specialisations are defined to be used by Parties (consents, permissions, etc.)

## How
The **How** section describes the **Rules** and **Constraints** that the Trust Scope Owner wants to enforce to all party types identified in the [**Who**](#who) section when acting on the context of the **Semantic Domain** defined in the [**What**](#what) section, basically defines **who does what**

### Rules and Constraints
The rules and constraints are used to define **Who** does **What** and are expressed using ODRL policies, and the rule "The party of a certain credential must be a human" becomes:
```json
{
  "@context": "http://www.w3.org/ns/odrl.jsonld",
  "@type": "Set",
  "uid": "https://example.org/policy/human-party",
  "profile": "https://w3id.org/sem-trust/v1/odrl-profile",
  "permission": [
    {
      "target": "https://example.org/credential-type/PartyCredential",
      "action": "use",
      "constraint": [
        {
          "leftOperand": "TrustedDigitalIdentity.controller",
          "operator": "eq",
          "rightOperand": "Human"
        }
      ]
    }
  ]
}
```
Rules published in TrustScope.hasScopePolicy are considered to be valid scope-wide and must be enforced by **Semantic Identity Provider** and **Trusted Identity Provider**. Rules embedded in Party.hasPolicy are to be cosidered valid in the scope on which the credential is presented and verified by any **verifier**.
Note: `TrustedDigitalIdentity.controller` is not a standard ODRL left operand, so it must be defined in an ODRL **profile** of the Trust Scope (referenced by the `profile` property above).
