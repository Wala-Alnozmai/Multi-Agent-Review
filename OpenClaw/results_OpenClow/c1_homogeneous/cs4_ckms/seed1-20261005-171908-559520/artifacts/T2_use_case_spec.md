**UC1: Request Key**

* Use Case ID: UC1
* Use Case Name: Request Key
* Actors involved: Developer
* Preconditions: The developer has a valid identity and is authenticated through the organization's identity provider.
* Postconditions: The system generates a key request and stores it in the vault with access controls.
* Main Flow:
    1. The developer initiates a key request through the system.
    2. The system authenticates the developer's identity.
    3. The system generates a key request and stores it in the vault with access controls.
* Alternative Flows:
    None
* System Operations:
    requestKey(): void

**UC2: Review Key Request**

* Use Case ID: UC2
* Use Case Name: Review Key Request
* Actors involved: Security Administrator
* Preconditions: The security administrator has a valid identity and is authenticated through multi-factor hardware tokens.
* Postconditions: The system updates the key request status based on the security administrator's approval or denial.
* Main Flow:
    1. The security administrator reviews the key request.
    2. The security administrator approves or denies the key request based on the organization's cryptographic policy.
    3. The system updates the key request status.
* Alternative Flows:
    None
* System Operations:
    reviewKeyRequest(keyRequestId: String): void

**UC3: Generate Key**

* Use Case ID: UC3
* Use Case Name: Generate Key
* Actors involved: None
* Preconditions: The system has a valid key request and the hardware security module is available.
* Postconditions: The system generates key material using the hardware security module and stores it in the vault with access controls.
* Main Flow:
    1. The system generates key material using the hardware security module.
    2. The system stores the generated key material in the vault with access controls.
* Alternative Flows:
    None
* System Operations:
    generateKey(): void

**UC4: Issue Credentials**

* Use Case ID: UC4
* Use Case Name: Issue Credentials
* Actors involved: None
* Preconditions: The system has generated a key and the developer has a valid key request.
* Postconditions: The system issues credentials to the requesting developer.
* Main Flow:
    1. The system issues credentials to the requesting developer.
* Alternative Flows:
    None
* System Operations:
    issueCredentials(): void

**UC5: Rotate Key**

* Use Case ID: UC5
* Use Case Name: Rotate Key
* Actors involved: None
* Preconditions: The system has a key configured with a rotation schedule.
* Postconditions: The system rotates the key and updates the key material.
* Main Flow:
    1. The system rotates the key based on the configured rotation schedule.
    2. The system updates the key material.
* Alternative Flows:
    None
* System Operations:
    rotateKey(): void

**UC6: Revocate Key**

* Use Case ID: UC6
* Use Case Name: Revocate Key
* Actors involved: Security Administrator
* Preconditions: The security administrator has reviewed a revocation request and approved high-risk revocations immediately.
* Postconditions: The system invalidates the key, updates the revocation list, and notifies all applications currently accessing it.
* Main Flow:
    1. The security administrator reviews a revocation request.
    2. The security administrator approves or denies the revocation request based on the organization's cryptographic policy.
    3. The system invalidates the key, updates the revocation list, and notifies all applications currently accessing it.
* Alternative Flows:
    None
* System Operations:
    revokeKey(keyId: String): void

**UC7: View Key Information**

* Use Case ID: UC7
* Use Case Name: View Key Information
* Actors involved: Developer
* Preconditions: The developer has a valid identity and is authenticated through the organization's identity provider.
* Postconditions: The system displays the developer's application's assigned keys, expiration dates, usage logs, and pending requests.
* Main Flow:
    1. The developer initiates a request to view key information.
    2. The system authenticates the developer's identity.
    3. The system displays the developer's application's assigned keys, expiration dates, usage logs, and pending requests.
* Alternative Flows:
    None
* System Operations:
    viewKeyInformation(): void

**UC8: Manage Cryptographic Policy**

* Use Case ID: UC8
* Use Case Name: Manage Cryptographic Policy
* Actors involved: Security Administrator
* Preconditions: The security administrator has a valid identity and is authenticated through multi-factor hardware tokens.
* Postconditions: The system updates the cryptographic policy and configures vault partitions.
* Main Flow:
    1. The security administrator initiates a request to manage the cryptographic policy.
    2. The security administrator updates the cryptographic policy and configures vault partitions.
* Alternative Flows:
    None
* System Operations:
    manageCryptographicPolicy(): void

**UC9: Monitor Key Operations**

* Use Case ID: UC9
* Use Case Name: Monitor Key Operations
* Actors involved: Auditor
* Preconditions: The auditor has a valid identity and is authenticated through the organization's identity provider.
* Postconditions: The system displays the auditor's access to all key operations, access logs, policy changes, and administrator actions for compliance reporting.
* Main Flow:
    1. The auditor initiates a request to monitor key operations.
    2. The system authenticates the auditor's identity.
    3. The system displays the auditor's access to all key operations, access logs, policy changes, and administrator actions for compliance reporting.
* Alternative Flows:
    None
* System Operations:
    monitorKeyOperations(): void

**UC10: Authenticate Users**

* Use Case ID: UC10
* Use Case Name: Authenticate Users
* Actors involved: None
* Preconditions: The system has a valid user request.
* Postconditions: The system authenticates the user's identity.
* Main Flow:
    1. The system authenticates the user's identity.
* Alternative Flows:
    None
* System Operations:
    authenticateUser(): void

**UC11: Maintain Audit Log**

* Use Case ID: UC11
* Use Case Name: Maintain Audit Log
* Actors involved: None
* Preconditions: The system has generated key material and stored it in the vault with access controls.
* Postconditions: The system maintains a tamper-evident audit log recording every key generation, access, rotation, revocation, policy change, and access-control modification with cryptographic timestamps.
* Main Flow:
    1. The system maintains a tamper-evident audit log.
* Alternative Flows:
    None
* System Operations:
    maintainAuditLog(): void

**UC12: Generate Reports**

* Use Case ID: UC12
* Use Case Name: Generate Reports
* Actors involved: None
* Preconditions: The system has generated key material and stored it in the vault with access controls.
* Postconditions: The system archives key metadata, generates usage and compliance reports, and exports audit logs for external review.
* Main Flow:
    1. The system generates reports.
* Alternative Flows:
    None
* System Operations:
    generateReports(): void