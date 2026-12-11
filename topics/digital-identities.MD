# Digital Identities
Digital identities are the first important piece to deal with when approaching "Semantic Trust" and also the easiest to be confused about; they can be seen as built on layers that always start from the **Cryptographic Identity Layer**.

## Digital Identities Layers
The idea behind introducing layers in digital identities is to provide a unique way to identify and categorise any digital identity and its related information. Each layer is characterised by different properties and information, which are important and used as a starting point for the next layer.
Here are the three layers:
- Cryptographic Identity Layer
- Trusted Identity Layer
- Semantic Identity Layer

![Layers](/media/digital-identity-layers.jpg)


## Cryptographic Identity Layer

This layer is always present and is the base layer, representing the foundation for all the other layers, and provides information regarding the keypair and its controller of the *private key* and how control is performed:
- **Anonymous** - no way to identify whether a human or a machine is the controller
- **Human controlled** - the controller is a human and the private key is **Hardware Protected** on a human-controlled device (or on a remote device + multifactor auth device)
- **Machine controlled** - the controller is a machine/service/device and has **Direct Access**  to the private key (that can be copied/stolen).

Surely, further combinations of controller/access are possible, but they do not really bring any value in identifying the controller

## Trusted Identity Layer

This layer is present when a **Trusted Identity Provider** (also referred to as **Trust Service Provider - TSP**) is needed to ensure that, for a certain scope, a Cryptographic Digital Identity is controlled by a **known trusted party**. The several types of trusted identity providers that can be selected depending on the scope and the needed level of trust are grouped into two main categories:

- **Self-Sovereign Identity-based** (or SSI-based) that relies on *decentralized identifiers* (DID), optionally anchored on a *distributed ledger* (DLT), to ensure trust across all parties of a scope under control of the provider itself in a privacy-preserving way.
  - **DID Bound** - This kind of provider trusts the "full" DID and its controller. NOTE that the list of cryptographic identities contained in the DID is up to the DID Controller, and for that reason, the provider cannot trust a specific cryptographic identity.
  - **Strongly Bound** - This kind of provider trusts ONLY a specific cryptographic identity (its public key) contained in the DID document.
- **Public Key Infrastructure-based** (or PKI-based) that relies on a standard PKI stack with a Certificate Authority (CA) that issues and revokes **X509 certificates** that are always bound to the public key of a cryptographic identity, and that contain additional information of the trusted party.

For both categories, there are three levels of trust
- **Scoped** - This kind of provider is self-operated by the subject who wants to provide trust in a certain scope (e.g. a data space governance authority, an ecosystem operator, an organisation, etc).
- **Standard** This kind of provider is part of an existing trusted PKI valid across a state or worldwide (e.g. the publicly trusted CAs that follow the CA/Browser Forum requirements for TLS X509 Certificates).
- **Qualified (Europe Only)** same as previous, but in this case, the provider is part of the European eIDAS framework and is a **Qualified Trust Service Provider** and is also used to perform Qualified Electronic Signatures.

Note: The two kinds of providers can be combined using an X509 certificate as one of the public keys of a DID Document, so that the best of both worlds work together

### Cryptographic and Trusted Identity Layers combined
Here is a list showing the result of the most commonly used combinations of the two Identity Layers used to classify actors :

| Combination | Description |
| --- | ----------- |
| Scoped Anonymous | Keypair bound to scope-issued credential (VC, X509) and no information about keypair control |
| Scoped Machine | Keypair bound to scope-issued credential (VC, X509) and direct access control by machine or process  |
| Scoped Human | Keypair bound to scope-issued credential (VC, X509) and managed by a device wallet controlled by a human (multi-factor authenticated) |
| Trusted Machine | Keypair bound (associated) to a credential (VC, X509) issued by a Trust Service Provider (TSP) and fully controlled by a machine or process |
| Trusted Human | Keypair bound (associated) to a credential (VC, X509) issued by a Trust Service Provider (TSP) and managed by a device wallet controlled by a human (multi-factor authenticated) |
| eIDAS Trusted Machine | Keypair bound (associated) to a credential (VC, X509) issued by an eIDAS Qualified Trust Service Provider (TSP) and fully controlled by machine or process |
| eIDAS Trusted Human | Keypair bound (associated) to a credential (VC, X509) issued by an eIDAS Qualified Trust Service Provider (TSP) and managed by a device wallet controlled by a human (multi-factor authenticated) |


## Semantic Identity Layer

This layer is where everything is put together, and the **Scope Owner** trusts one or more **Trusted Identity Provider**, defines the **Semantic Model**, entitles one or more **Semantic Identity Provider** to onboard **Trusted Digital Identities** by enriching them with semantic information, and making them become **Semantic Digital Identities** that can operate as part of the scope.

The two most used forms of information enrichment are:
- Using Attributes in conjunction with PKI-based trusted identities
- Using Verifiable Credentials in conjunction with SSI-based trusted identities


## The Scope - all layers together

Here is what is needed to combine the above layers to define a Scope:

- Scope Owner -> who is defining the scope
- Trusted Identity Provider -> who is ensuring that all actors are Trustworthy ( **Trusted Digital Identities**)
- Semantic Model -> which information is useful to define the scope and the actors participating in it
- Semantic Identity Provider Issuers -> trusted digital identity/s who are entitled to issue and revoke the above information
- The technical details -> how and if one semantic information can be issued/verified in real-time

Below are the most common/spread scopes and their description

#### Organisation 
This scope is defined by an organisation that onboards its employees and manages their Identity, Roles, Permissions, etc to be used internally within the organisation.

| Scope element        | Description |
| --- | ----------- |
| Scope Owner | The organisation itself |
| Trusted ID Provider | The organisation itself for both Humans and Machines |
| Semantic Model | Identity information, Hierarchy information, Roles, Permissions (defined using Verifiable Credentials) |
| Semantic ID Issuers | The trusted digital identities controlled by the organisation that are entitled to issue VC containing semantic information, such as the HR department |
| Technical Info | SSI-Based Strongly Bound + Bitstring Status List |


#### Generic Ecosystem
This scope is defined by an ecosystem governance that onboards members, assigning them specific **Ecosystem Roles and Identity Attributes** used to establish which kind of interactions a member can perform with the other members in the ecosystem.

| Scope element        | Description |
| --- | ----------- |
| Scope Owner | The Ecosystem Governance |
| Trusted ID Provider | The Ecosystem Governance itself for both Humans and Machines |
| Semantic Model | Membership information, Roles, Permissions, Rights (defined using Verifiable Credentials) |
| Semantic ID Issuers | The trusted digital identities controlled by the governance that are entitled to issue VC containing semantic information |
| Technical Info | SSI-Based Strongly Bound + Distributed Ledger based trusted list |

#### Simpl-Open Dataspace
This scope is defined by a data space Governance Authority that wants to define and "run" a data space using the Simpl-Open middleware

| Scope element        | Description |
| --- | ----------- |
| Scope Owner | The data space governance authority |
| Trusted ID Provider | The data space governance itself for Machines and an eIDAS Qualified Trust Service Provider for Humans  |
| Semantic Model | Identity information, Roles, Rights, Permissions (defined using Identity Attributes) |
| Semantic ID Issuers | The trusted digital identities deployed in the data space governance authority Agent that are entitled to issue signed proof containing semantic information |
| Technical Info | PKI-Based + Security Attributes Provider |

#### EDC Dataspace
This scope is defined by a data space Governance Authority that wants to define and "run" a data space using the EDC (Eclipse Dataspace Components) platform

| Scope element        | Description |
| --- | ----------- |
| Scope owner | The data space governance authority |
| Trusted ID Provider | No central provider: participants self-manage their DIDs (typically `did:web`) and trust is established through Membership VCs issued by the data space governance authority (Decentralized Claims Protocol). Human identities are not in the scope of EDC |
| Semantic Model | Identity information, Roles, Rights, Permissions (defined using Verifiable Credentials) |
| Semantic ID Issuers | The trusted digital identities controlled by the data space governance authority that are entitled to issue VC containing semantic information  |
| Technical Info | SSI-Based + Bitstring Status List |

#### IA Agentic Ecosystem 
This scope is defined by an organisation that onboards its end-users with Identity, Roles, Permissions, etc to be used to implement IAA within the ecosystem. The organisation also onboards AI agents and MCPs as trusted parties with a minimal set of permissions but can be delegated temporarly by the end users

| Scope element        | Description |
| --- | ----------- |
| Scope Owner | The organisation itself |
| Trusted ID Provider | The organisation itself for both Humans and Machines (services and AI agents) |
| Semantic Model | Identity information, Hierarchy information, Roles, Permissions (defined using Verifiable Credentials) |
| Semantic ID Issuers | The trusted digital identities controlled by the organisation that are entitled to issue VC containing semantic information, such as the Identity, Authentication and Authorisation (IAA) information used by all the parties |
| Technical Info | SSI-Based Strongly Bound + Bitstring Status List |
