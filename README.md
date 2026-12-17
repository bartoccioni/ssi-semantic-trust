# Identification, Authentication, Authorisation (IAA) Trust implemented using Self Sovereign Identity (SSI) and the Semantic Web (JSON-LD)
## Abstract
This repository contains the *Handbook* of all the concepts, ideas, clarifications, information and models that I've gathered, created, and designed during the last 3 years focused on these topics. The main purpose of making this handbook is to provide easy-to-read explanations, guidelines and solutions based on my personal knowledge, experience and opinion. The most challenging task I decided to address here is trying to **lower the technical barriers** to enter this world, which is one of the most demanding in terms of technical knowledge.
## The `List`
The `List` is like a summary that contains all the above-mentioned topics and can be used sequentially or by randomly accessing a specific topic; the only rule is that you may need some of the previous topics' content to fully understand the one you choose.

- [Technical knowledge background](./topics/tech-knowledge.MD)
- [Digital Identities](./topics/digital-identities.MD)
  - [Cryptographic Identity Layer](./topics/digital-identities.MD#cryptographic-identity-layer)
  - [Trusted Identity Layer](./topics/digital-identities.MD#trusted-identity-layer)
  - [Semantic Identity Layer](./topics/digital-identities.MD#semantic-identity-layer)
  - [The Scope - all layers together](./topics/digital-identities.MD#the-scope---all-layers-together)
- [Semantic Model of IAA (Identification, Authentication, Authorisation)](./topics/semantic-model.MD)
  - [Know who you trust](./topics/semantic-model.MD#know-who-you-trust)
    - Trusted Digital Identity
    - Trusted Identity Provider
  - [Define what you trust](./topics/semantic-model.MD#define-what-you-trust)
    - Trust Scope
    - Party and Delegation
  - [Extend your trust](./topics/semantic-model.MD#extend-your-trust)
    - Trust Relation and Federation
  - [Trustworthy human in the loop](./topics/semantic-model.MD#trustworthy-human-in-the-loop)
    - Assertions (Signatures, Permissions, Acceptances, Consents, Acknowledges)
- [SSI Trust Architecture Document](./topics/ssi-trust-architecture.MD) (guideline and template)
  - [How to use this guideline](./topics/ssi-trust-architecture.MD#how-to-use-this-guideline)
  - [**Scope**](./topics/ssi-trust-architecture.MD#scope)
  - [**Who**](./topics/ssi-trust-architecture.MD#who) is involved
    - [Trust Scope Owner](./topics/ssi-trust-architecture.MD#trust-scope-owner)
    - [Trusted Identity Providers](./topics/ssi-trust-architecture.MD#trusted-identity-providers)
    - [Party Types](./topics/ssi-trust-architecture.MD#party-types)
    - [Semantic Identity Providers](./topics/ssi-trust-architecture.MD#semantic-identity-providers)
    - [Verifiers](./topics/ssi-trust-architecture.MD#verifiers)
  - [**What**](./topics/ssi-trust-architecture.MD#what) is the subject
    - [Use and customise the Model](./topics/ssi-trust-architecture.MD#use-and-customise-the-model)
    - [PartyCredential specialisations](./topics/ssi-trust-architecture.MD#partycredential-specialisations)
    - [Assertions specialisations](./topics/ssi-trust-architecture.MD#assertions-specialisations)
    - [Integrate the Model](./topics/ssi-trust-architecture.MD#integrate-the-model)
    - [Vocabularies and Schemas](./topics/ssi-trust-architecture.MD#vocabularies-and-schemas)
  - [**How**](./topics/ssi-trust-architecture.MD#how) it is done ([**Who**](./topics/ssi-trust-architecture.MD#who) does [**What**](./topics/ssi-trust-architecture.MD#what))
    - [Rules and Constraints](./topics/ssi-trust-architecture.MD#rules-and-constraints)
      - [sem-trust ODRL profile](./odrl/sem-trust-odrl-profile.ttl) and its [JSON-LD context](./odrl/sem-trust-odrl-context.jsonld)
    - [Delegation](./topics/ssi-trust-architecture.MD#delegation)
    - [Verification Procedure](./topics/ssi-trust-architecture.MD#verification-procedure)
  - [**Technical Details**](./topics/ssi-trust-architecture.MD#technical-details)
  - [**Trust Relations**](./topics/ssi-trust-architecture.MD#trust-relations) (optional)
  - [**Security Considerations**](./topics/ssi-trust-architecture.MD#security-considerations)
  - [Example: Organisation Trust Architecture Document](./topics/tad-example-organisation.MD)
  - [Example: AI Agentic Ecosystem Trust Architecture Document](./topics/tad-example-agentic-ecosystem.MD) and its [Verifiable Credentials](./examples/agentnet/README.md)
  - [Example: Least-privilege AI Agents Trust Architecture Document](./topics/tad-example-delegated-agents.MD) and its [Verifiable Credentials](./examples/taskmesh/README.md)
- [Semantic Model in action](./topics/semantic-model-in-action.MD) [WIP]
  - Trust across Anonymous Cryptographic Identities (e.g. AI Agents, Applications, Services)
  - Delegation chain, how to act "on behalf of"
  - IAA for Data Spaces and Federation between Data Spaces

