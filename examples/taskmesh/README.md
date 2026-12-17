# TaskMesh example credentials
The Verifiable Credentials implementing the [Least-privilege AI Agents Trust Architecture Document](../../topics/tad-example-delegated-agents.MD) (TaskMesh). All the parties, domains and keys are fictional.

The scenario: Carla's assistant agent is onboarded with a baseline credential that only allows `Discover`. To book a dentist appointment, Carla delegates to it, for 4 hours, a subset of her own permissions (`ReadData`, `WriteData`, `Pay`, with a `spendingLimit` of 100 EUR), keeping `ShareData` and `ManageAccount` for herself. The agent then asks the Payment Gateway to pay the clinic, in one of two alternative ways:
- a 30 EUR deposit, executed autonomously since it is within the delegation and below 50 EUR (rule R6);
- the full 90 EUR fee, which being above 50 EUR also requires Carla's ActionApproval (rule R6).

```mermaid
flowchart LR
  OWN["Trust Scope Owner<br/>(TaskMesh Foundation)"] -- "04 TrustScope<br/>01-03 TDIs + TIP" --> PROV["Providers:<br/>Identity Provider, Registry"]
  PROV -- "05 TDI (Human)<br/>06 UserPartyCredential" --> CARLA["Carla<br/>Human User"]
  PROV -- "08 TDI (Machine)<br/>09 baseline AgentPartyCredential<br/>Discover only" --> AGENT["Assistant agent<br/>AI Agent"]
  CARLA -- "10 delegated AgentPartyCredential<br/>ReadData, WriteData, Pay<br/>100 EUR, 4 hours" --> AGENT
  AGENT -- "11 / 12 ActionRequestCredential<br/>30 / 90 EUR" --> REQ(("Action"))
  CARLA -- "13 ActionApproval<br/>(90 EUR only)" --> REQ
  AGENT -- "presentation" --> PAY["Payment Gateway"]
```

## Files

| Folder | Content |
|---|---|
| [`credentials/`](credentials) | The 13 credentials, numbered in chain-of-trust order |
| [`status-lists/`](status-lists) | The 2 Bitstring Status List credentials referenced by the revocable credentials (nothing revoked) |
| [`presentations/`](presentations) | The two alternative Verifiable Presentations sent by the agent to the Payment Gateway |
| [`keys/`](keys) | The public keys (JWK) of all the parties and their `publicKeyDigest` |
| [`contexts/`](contexts) | The TaskMesh JSON-LD context (`https://trust.taskmesh.example/context.jsonld`) |
| [`generate.py`](generate.py) | Generates all the files |
| [`validate.py`](validate.py) | Validates all the files |

| # | Credential | Issuer | Implements |
|---|---|---|---|
| 01-02 | TrustedDigitalIdentity of the Identity Provider and of the Registry | Trust Scope Owner (bootstrap) | Who: Trust Scope Owner |
| 03 | TrustedIdentityProvider of the Identity Provider | Trust Scope Owner | Who: Trusted Identity Providers |
| 04 | TrustScope | Trust Scope Owner | Scope, `hasScopePolicy` R1-R6 |
| 05-06 | TrustedDigitalIdentity (Human) and UserPartyCredential of Carla | Identity Provider, Registry | Human User, rule R1 |
| 07 | AgentTermsAcknowledgement | Carla | Assertions |
| 08-09 | TrustedDigitalIdentity (Machine) and baseline AgentPartyCredential of the assistant | Identity Provider, Registry | AI Agent, rule R2 |
| 10 | Delegated AgentPartyCredential of the assistant | Carla (delegation) | Delegation, rules R3, R4, R5 |
| 11-12 | ActionRequestCredential for the 30 EUR deposit and for the 90 EUR full fee | Assistant agent | Integrate the Model |
| 13 | ActionApproval of the 90 EUR request | Carla | Assertions, rule R6 |

## Conventions
The same as the [AgentNet example](../agentnet/README.md#conventions): unsecured VC Data Model 2.0 documents, `urn:uuid` ids for private credentials resolved against the same presentation, SRI sha384 digests of the canonical JSON, keys derived from public seeds. In addition, an ActionRequestCredential links its delegation with `delegation` and carries the delegation's digest in `relatedResource`.

## Run
```
python3 generate.py   # regenerate all the files (deterministic)
python3 validate.py   # JSON-LD, LinkML and trust-chain checks (needs rdflib, jsonschema, linkml, network for the VC v2 context)
```
The validator checks that every term is defined by the contexts and every document expands as JSON-LD, that every credential subject conforms to the [sem-trust LinkML model](../../linkml/sem-trust.yaml), and the trust chain: one provider of each kind, links, key bindings, issuers, revocation status, the general delegation rules (digest, holder = issuer, `delegatable`, subset of values, validity), the `operator`, `task` and 24-hour limit of the delegation, and the TaskMesh rules R1 to R6. Rule R6 is also run on tampered presentations that it must reject: a 90 EUR payment without approval, a `ShareData` or `ManageAccount` request, a payment above the `spendingLimit`, and an approval whose digest does not match the request.
