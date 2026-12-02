# Technical Knowledge Required
This section is dedicated to list all the technical specifications, information, and backgrounds needed to understand the rest of the repository documentation.

- [JSON-LD (JavaScript Object Notation for Linked Data 1.1)](https://www.w3.org/TR/json-ld11/) is a W3C standard for expressing [Linked Data](https://www.w3.org/DesignIssues/LinkedData.html) using familiar JSON syntax.

- [Decentralized Identifiers (DIDs)](https://www.w3.org/TR/did-1.0/) are URIs that enable verifiable, self-sovereign digital identity without requiring a single centralised registry or authority, although they may be anchored in distributed or decentralised registries. A DID resolves to a DID Document that typically contains one or more verification methods, each associated with cryptographic key material.

- [Public-key cryptography](https://en.wikipedia.org/wiki/Public-key_cryptography) or asymmetric cryptography, is the field of cryptographic systems that use pairs of related keys. Each key pair consists of a public key and a corresponding private key.

- [Public Key infrastructure (PKI)](https://en.wikipedia.org/wiki/Public_key_infrastructure) that basically is a set of roles, policies, hardware, software and procedures needed to create, manage, distribute, use, store and revoke digital certificates and manage public-key encryption.

- [SHACL (Shapes Constraint Language)](https://www.w3.org/TR/shacl/) is a W3C standard for defining shapes, i.e., constraints on RDF graphs, and validating that data (RDF graphs) conform to those shapes.
Shapes express constraints on property paths, cardinalities, datatype restrictions, and logical combinations, and may use extension languages like SPARQL to express more complex validation rules.

- [W3C Verifiable Credentials Data Model v2.0 (VCs)](https://www.w3.org/TR/vc-data-model-2.0/) are used to express assertions (claims) about one or more subjects in a cryptographically verifiable, machine-readable form.

- [Securing Verifiable Credentials using JOSE and COSE](https://www.w3.org/TR/vc-jose-cose/) defines how to secure credentials and presentations conforming VC data model with JSON Object Signing and Encryption (JOSE), Selective Disclosure for JWTs, and CBOR Object Signing and Encryption (COSE) [RFC9052]. This enables the VC data model to be implemented with standards for signing and encryption that are widely adopted.

- [ODRL Information Model 2.2 (Open Digital Rights Language)](https://www.w3.org/TR/odrl-model/) is a W3C policy expression language used to represent permissions, prohibitions, obligations and the constraints under which they apply.

- [Subresource Integrity (SRI)](https://www.w3.org/TR/sri/) defines how to express a cryptographic digest of a resource (e.g. `sha384-...`) so that a consumer can verify that the fetched resource has not been modified.

- [W3C VC-Bitstring Status List](https://www.w3.org/TR/vc-bitstring-status-list/) defines a privacy-preserving, space-efficient mechanism to encode the revocation or suspension status of many Verifiable Credentials in a single bitstring.

