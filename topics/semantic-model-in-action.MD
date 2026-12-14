# Semantic Model in Action



## Trust Scope Credential

### TrustScope credential specialisation examples

Several specialisations of the **TrustScopeCredential** can be easily defined, for example:

#### **Organisation Trust Scope** 
This specialisation is a self-issued credential that entitles the issuing organisation to define its *Roles/Identity Attributes* to be used to identify and authorise its parties:

   - **scope** - *Organization Credential Management* (OCM).
   - **trusted issuers** - the organisation itself, assigning and revoking *Roles/Identity Attributes* and **Domain Specific Credentials** to its parties (users, natural persons, endpoint services, etc) by issuing **PartyCredentials**.
   - **vocabularies** and **schemas** - define and validate the semantics of *Roles/Identity Attributes* and **Domain Specific Credentials** that are valid in the defined scope.
   - **trusted identity providers** - the organisation itself, guaranteeing the **Trusted Digital Identities** of its parties.

#### **Ecosystem Trust Scope**
This specialisation is a self-issued credential that entitles an Ecosystem operator to define:

   - **scope** - manage an *Ecosystem* (onboarding/offboarding/role assignment etc.).
   - **trusted issuers** - the Ecosystem itself, assigning and revoking *Roles/Identity Attributes* and **Domain Specific Credentials** to its members (other Participants) by issuing **MembershipPartyCredentials**. <!-- the Ecosystem Governance Authority? -->
   - **vocabularies** and **schemas** - define and validate the semantics of *Roles/Identity Attributes* and **Domain Specific Credentials** valid in the defined scope.
   - **trusted identity providers** - the Ecosystem itself, guaranteeing the **Trusted Digital Identities** of its members.

## Party Credential

### Private Party Credential

**Party Credentials** containing PII are not considered to be published and resolvable via their **id** to everybody, instead, they are intended to be stored in secure storage such as a wallet, secure storage device, secure vault storage, etc.
An example of this type of credential is the **NaturalPersonPartyCredential**, issued by an Organisation to one of its users/employees, with the purpose to entitle a Natural Person to interact with Relying Parties(RP) in the context of the organisation.

### Public Party Credential

A public party credential is a **Party Credential** containing data that can be publicly accessed and queried.
An example of this is the **MembershipPartyCredential** issued by a Trusted Issuer of a specific Trust scope (Organisation, Ecosystem, Data space, etc) to a Trusted Digital Identity in order to attest its Membership status in the scope context.


#### Private Party Credential Example

The following **NaturalPersonPartyCredential** example represents the scenario where the Participant **did:web:did.actor:alice** is issuing a credential that asserts several claims (givenName, surname, idRoles etc).
This Credential is not published (the **id** is not public) and MUST be stored in the wallet of the holder. 

Note that the `holderIdentity` property is a resolvable link to a **Strongly Bound TrustedDigitalIdentity** credential, whose `publicKeyId` references the keypair of the **Holder** (in this example a `did:key` identifying the public key of the target wallet).

```json
{
  "@context": [
    "https://www.w3.org/ns/credentials/v2"
  ],
  "type": [
    "VerifiableCredential",
    "PartyCredential",
    "NaturalPersonPartyCredential"
  ],
  "issuer": "did:web:did.actor:alice",
  "validFrom": "2024-01-01T00:00:00Z",
  "credentialSubject": {
    "holderIdentity": "https://did.actor/alice/credentials/trusted-digital-identity/bob-wallet",
    "trustScope": "https://did.actor/alice/credentials/trust-scope",
    "givenName": "Bob",
    "surname": "Smith",
    "identityRoles": ["User"],
    "delegatable": false
  },
  "credentialStatus": {
    "id": "https://did.actor/alice/status/1#42",
    "type": "BitstringStatusListEntry",
    "statusPurpose": "revocation",
    "statusListIndex": "42",
    "statusListCredential": "https://did.actor/alice/status/1"
  }
}
```



### Party Credential Specialisation examples

Here, some of the possible Party Credential specialisations are defined.

#### Natural Person Party Credential

This credential is issued by a Participant to entitle a natural person (usually one of their users/employees) to interact with other Relying Parties belonging to other Participants.

This is how `Natural Person Party Credential` will be defined by the following attributes in addition to Party Credential attributes:

<!-- I guess that the table below should be reviewed -->

| Attribute      | Type.Value/Voc | Mandatory | Comment                       |
|----------------|----------------|-----------|-------------------------------|
| `givenName` | String         | Yes       | Name of the natural person    |
| `surname`   | String         | Yes       | Surname of the natural person |

#### Legal Person Party Credential

This credential is issued by a Legal Person Participant to entitle another legal person (e.g. a subsidiary or an affiliated organisation) to interact with other Relying Parties belonging to other Participants on its behalf.

This is how `Legal Person Party Credential` will be defined by the following attributes in addition to Party Credential attributes:

| Attribute                   | Type.Value/Voc | Mandatory | Comment                                         |
|-----------------------------|----------------|-----------|-------------------------------------------------|
| `organizationIdentifier` | String         | Yes       | Organization Identifier used in the eIDAS rules |

#### Service Party Credential

This credential is issued by a Participant to entitle an automated service (usually an automated process) to interact with other Relying Parties belonging to other Participants.

This is how `Service Party Credential` will be defined by the following attributes in addition to Party Credential attributes

| Attribute    | Type.Value/Voc | Mandatory | Comment                                               |
|--------------|----------------|-----------|-------------------------------------------------------|
| `baseURL` | URI            | Yes       | The base URL endpoint where the service is accessible |

#### Membership Party Credential

This credential is issued by a Trusted Issuer of a specific Trust scope (Organisation, Ecosystem, Data space, etc) to a Trusted Digital Identity in order to attest its Membership status.


## Assertion

#### SignedAgreementCredential

The **SignedAgreementCredential** is a specialisation of the **AssertionCredential** with `assertionType` `Signature` that represents a *Revocable Signed Agreement* given by a participant to a specific subject (e.g. Data Usage Agreement, GDPR Agreement, etc.) and the only difference is that it can be revoked.

 
#### Data Usage Agreement Example

In a Data Transaction the **Data Provider**(did:web:provider.com) and a **Data Consumer**(did:web:consumer.com) must agree to a **Data Usage Agreement** (**id** "https://provider.com/data-usage-contract.654321") and this is done treating "Signatures" as a **Verifiable Credential** that the legal representative (a human) of each Participant can issue and sign. 
In this way, when all Participants have issued their SignedAgreementCredential referencing the contract it will be possible to create Verifiable Presentations that contain all the Signatures.

Here is an example of the SignedAgreementCredential issued by the legal representative of the Data Consumer:


```json

{
  "@context": [
    "https://www.w3.org/ns/credentials/v2"
  ],
  "type": [
    "VerifiableCredential",
    "AssertionCredential",
    "SignedAgreementCredential"
  ],
  "id": "urn:uuid:3f2c9a1e-7b4d-4c8e-9a51-2d6f0e8b7c13",
  "issuer": "did:web:consumer.com:users:legal-representative",
  "validFrom": "2023-07-28T12:31:49.074Z",
  "validUntil": "2023-10-26T12:31:49.074Z",
  "credentialSubject": {
    "type": "dataUsageContract",
    "id": "https://provider.com/data-usage-contract.654321",
    "assertionType": "Signature",
    "humanIdentity": "https://consumer.com/credentials/trusted-digital-identity/legal-representative",
    "digestSRI": "sha384-lHKDHh0msc6pRx8PhDOMkNtSI8bOfsp4giNbUrw71nXXLf13nTqNJoRp3Nx+ArVK"
  },
  "credentialStatus": {
    "id": "https://consumer.com/status/1#127",
    "type": "BitstringStatusListEntry",
    "statusPurpose": "revocation",
    "statusListIndex": "127",
    "statusListCredential": "https://consumer.com/credentials/status/1"
  }
}
```




