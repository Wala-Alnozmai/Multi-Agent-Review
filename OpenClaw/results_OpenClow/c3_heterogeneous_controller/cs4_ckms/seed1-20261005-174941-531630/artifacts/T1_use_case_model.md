**Part 1 — Requirements Analysis**

**Functional Requirements (FR):**

FR1: The system shall allow developers to request cryptographic keys specifying key type, algorithm, intended use, and rotation schedule.
FR2: The system shall authenticate developers through the organization's identity provider.
FR3: The system shall enable security administrators to review, approve, or deny key requests based on cryptographic policy.
FR4: The system shall assign approved keys to designated key vaults partitioned by environment (development, staging, production).
FR5: The system shall generate key material using a hardware security module and store it securely in the assigned vault.
FR6: The system shall issue scoped vault access tokens to developers for key retrieval.
FR7: The system shall enforce mandatory expiration dates for keys based on their algorithm and use case.
FR8: The system shall enforce a minimum 90-day advance notice before key expiration.
FR9: The system shall queue automatic rotation for keys configured with rotation schedules.
FR10: The system shall allow developers to request early rotation or revocation of keys.
FR11: The system shall allow security administrators to review and approve high-risk revocation requests.
FR12: The system shall invalidate revoked keys, update the revocation list, and notify affected applications.
FR13: The system shall allow developers to view assigned keys, expiration dates, usage logs, and pending requests.
FR14: The system shall allow security administrators to manage cryptographic policy and configure vault partitions.
FR15: The system shall allow security administrators to suspend developer access during security incidents.
FR16: The system shall allow auditors read-only access to key operations, logs, policy changes, and administrator actions.
FR17: The system shall maintain a tamper-evident audit log with cryptographic timestamps for all key-related events.
FR18: The system shall generate usage and compliance reports at the end of each compliance period.
FR19: The system shall export audit logs for external review.
FR20: The system shall ensure atomic operations for key generation, rotation, and revocation.

**Non-Functional Requirements (NFR):**

NFR1: The system shall ensure secure transmission of keys, never transmitting them in plaintext.
NFR2: The system shall enforce strict access controls for key vaults.
NFR3: The system shall provide a user-friendly interface for developers and administrators.
NFR4: The system shall ensure high availability and scalability to support multiple tenants in a cloud environment.
NFR5: The system shall comply with relevant regulatory standards for cryptographic key management.
NFR6: The system shall provide comprehensive logging and auditing capabilities.
NFR7: The system shall ensure data integrity and confidentiality for all key-related operations.
NFR8: The system shall provide timely notifications for key-related events (e.g., upcoming expiration, revocation).
NFR9: The system shall support integration with the organization's identity provider for developer authentication.
NFR10: The system shall support integration with multi-factor hardware tokens for administrator authentication.

**Part 2 — Use Case Modeling**

**Actors:**

- Developer
- Security Administrator
- Auditor

**Use Cases:**

- UC1: Request Cryptographic Key (Developer)
  - Description: Developers request cryptographic keys specifying key type, algorithm, intended use, and rotation schedule.
- UC2: Review Key Requests (Security Administrator)
  - Description: Security administrators review, approve, or deny key requests based on cryptographic policy.
- UC3: Assign Key to Vault (Security Administrator)
  - Description: Approved keys are assigned to designated key vaults partitioned by environment.
- UC4: Generate and Store Key (System)
  - Description: The system generates key material using a hardware security module and stores it securely in the assigned vault.
- UC5: Issue Vault Access Token (System)
  - Description: The system issues scoped vault access tokens to developers for key retrieval.
- UC6: Enforce Key Expiration (System)
  - Description: The system enforces mandatory expiration dates for keys based on their algorithm and use case.
- UC7: Queue Automatic Rotation (System)
  - Description: The system queues automatic rotation for keys configured with rotation schedules.
- UC8: Request Early Rotation/Revocation (Developer)
  - Description: Developers can request early rotation or revocation of keys.
- UC9: Review and Approve High-Risk Revocations (Security Administrator)
  - Description: Security administrators review and approve high-risk revocation requests.
- UC10: Invalidate and Notify (System)
  - Description: The system invalidates revoked keys, updates the revocation list, and notifies affected applications.
- UC11: View Assigned Keys and Logs (Developer)
  - Description: Developers can view assigned keys, expiration dates, usage logs, and pending requests.
- UC12: Manage Cryptographic Policy (Security Administrator)
  - Description: Security administrators manage the cryptographic policy and configure vault partitions.
- UC13: Suspend Developer Access (Security Administrator)
  - Description: Security administrators suspend developer access during security incidents.
- UC14: Access Audit Information (Auditor)
  - Description: Auditors have read-only access to key operations, logs, policy changes, and administrator actions.
- UC15: Maintain Audit Log (System)
  - Description: The system maintains a tamper-evident audit log with cryptographic timestamps for all key-related events.
- UC16: Generate Compliance Reports (System)
  - Description: The system generates usage and compliance reports at the end of each compliance period.
- UC17: Export Audit Logs (System)
  - Description: The system exports audit logs for external review.
- UC18: Ensure Atomic Key Operations (System)
  - Description: The system ensures atomic operations for key generation, rotation, and revocation.

**UML Use Case Diagram (PlantUML):**

```plantuml
@startuml
title Cryptographic Key Management System Use Case Diagram

skinparam background #FFFFFF
skinparam handNotation Natural

rectangle System as Sys
rectangle Developer as Dev
rectangle SecurityAdmin as SA
rectangle Auditor as Aud

Dev <|> Sys : UC1 Request Cryptographic Key
SA <|> Sys : UC2 Review Key Requests
SA <|> Sys : UC3 Assign Key to Vault
Sys : UC4 Generate and Store Key
Sys : UC5 Issue Vault Access Token
Sys : UC6 Enforce Key Expiration
Sys : UC7 Queue Automatic Rotation
Dev : UC8 Request Early Rotation/Revocation
SA : UC9 Review and Approve High-Risk Revocations
Sys : UC10 Invalidate and Notify
Dev : UC11 View Assigned Keys and Logs
SA : UC12 Manage Cryptographic Policy
SA : UC13 Suspend Developer Access
Aud : UC14 Access Audit Information
Sys : UC15 Maintain Audit Log
Sys : UC16 Generate Compliance Reports
Sys : UC17 Export Audit Logs
Sys : UC18 Ensure Atomic Key Operations

Dev || SA || Aud -->> Sys
@enduml
```

This structured document captures all functional and non-functional requirements, identifies actors and use cases, and provides a UML use-case diagram in PlantUML notation for the Cryptographic Key Management System (CKMS).