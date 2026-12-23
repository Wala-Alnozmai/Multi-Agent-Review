**Functional Requirements:**

FR1: Developers can request cryptographic keys and certificates for their applications.
FR2: Security administrators review key requests, approve or deny them based on the organization's cryptographic policy.
FR3: The system generates the key material using a hardware security module.
FR4: The system stores the key material in the vault with access controls.
FR5: The system issues credentials to the requesting developer.
FR6: Keys are never transmitted in plaintext.
FR7: Developers can request early rotation or revocation through the system.
FR8: Security administrators review revocation requests, approve high-risk revocations immediately.
FR9: The system invalidates the key, updates the revocation list, and notifies all applications currently accessing it.
FR10: Developers access active keys only through the vault API using their scoped tokens.
FR11: Security administrators manage the cryptographic policy, configure vault partitions, and suspend developer access when a security incident is detected.
FR12: Auditors have read-only access to all key operations, access logs, policy changes, and administrator actions for compliance reporting.
FR13: The system maintains a tamper-evident audit log recording every key generation, access, rotation, revocation, policy change, and access-control modification.
FR14: The system archives key metadata, generates usage and compliance reports, and exports audit logs for external review.
FR15: Key generation, rotation, and revocation operations are atomic.

**Non-Functional Requirements:**

NFR1: The system ensures the confidentiality, integrity, and authenticity of cryptographic keys.
NFR2: The system enforces a minimum 90-day advance notice before key expiration.
NFR3: The system provides secure access controls for key material.
NFR4: The system maintains a comprehensive audit log for compliance reporting.
NFR5: The system ensures the availability of key operations and access to key metadata.

**Actors:**

* Developer: Requests cryptographic keys and certificates for their applications.
* Security Administrator: Reviews key requests, approves or denies them, and manages the cryptographic policy.
* Auditor: Has read-only access to all key operations, access logs, policy changes, and administrator actions for compliance reporting.

**Use Cases:**

* UC1: Request Key (Developers request cryptographic keys and certificates for their applications.)
* UC2: Review Key Request (Security Administrators review key requests, approve or deny them based on the organization's cryptographic policy.)
* UC3: Generate Key Material (The system generates the key material using a hardware security module.)
* UC4: Store Key Material (The system stores the key material in the vault with access controls.)
* UC5: Issue Credentials (The system issues credentials to the requesting developer.)
* UC6: Request Early Rotation or Revocation (Developers can request early rotation or revocation through the system.)
* UC7: Review Revocation Request (Security Administrators review revocation requests, approve high-risk revocations immediately.)
* UC8: Invalidate Key (The system invalidates the key, updates the revocation list, and notifies all applications currently accessing it.)
* UC9: Access Active Key (Developers access active keys only through the vault API using their scoped tokens.)
* UC10: Manage Cryptographic Policy (Security Administrators manage the cryptographic policy, configure vault partitions, and suspend developer access when a security incident is detected.)
* UC11: Review Key Operations (Auditors have read-only access to all key operations, access logs, policy changes, and administrator actions for compliance reporting.)
* UC12: Maintain Audit Log (The system maintains a tamper-evident audit log recording every key generation, access, rotation, revocation, policy change, and access-control modification.)
* UC13: Archive Key Metadata (The system archives key metadata, generates usage and compliance reports, and exports audit logs for external review.)
* UC14: Ensure Atomic Operations (Key generation, rotation, and revocation operations are atomic.)

**UML Use Case Diagram (PlantUML):**

```plantuml
@startuml
left to right direction
actor "Developer"
actor "Security Administrator"
actor "Auditor"
rectangle "Cryptographic Key Management System" {
  (Request Key) [FR1]
  (Review Key Request) [UC2]
  (Generate Key Material) [UC3]
  (Store Key Material) [UC4]
  (Issue Credentials) [UC5]
  (Request Early Rotation or Revocation) [UC7]
  (Access Active Key) [UC9]
  (Manage Cryptographic Policy) [UC10]
  (Review Key Operations) [UC11]
  (Maintain Audit Log) [UC12]
  (Archive Key Metadata) [UC13]
  (Ensure Atomic Operations) [UC14]
}

Developer --> (Request Key)
Security Administrator --> (Review Key Request)
Auditor --> (Review Key Operations)

@enduml
```