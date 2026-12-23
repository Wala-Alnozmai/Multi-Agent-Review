## Use Case Specifications

### UC1: Request Cryptographic Key (Developer)

1. **Actors:** Developer
2. **Preconditions:**
   - Developer is authenticated through the organization's identity provider.
3. **Postconditions:**
   - A key request is created and added to the queue for review.
4. **Main Flow:**
   1. Developer specifies key type, algorithm, intended use, and rotation schedule.
   2. Developer submits the key request.
   3. The system validates the request against cryptographic policy.
   4. The system adds the request to the queue for security administrator review.
5. **Alternative Flows:**
   - 1a: If validation fails, the system notifies the developer with an error message.
6. **System Operations:**
   - `submitKeyRequest(keyType: String, algorithm: String, intendedUse: String, rotationSchedule: RotationSchedule): Void`

### UC2: Review Key Requests (Security Administrator)

1. **Actors:** Security Administrator
2. **Preconditions:**
   - Security administrator is authenticated through multi-factor hardware tokens.
3. **Postconditions:**
   - Key request is approved or denied based on cryptographic policy.
4. **Main Flow:**
   1. Security administrator accesses the key request queue.
   2. Security administrator reviews the key request against cryptographic policy.
   3. Security administrator approves or denies the request.
   4. If approved, the system assigns the key to a designated vault.
5. **Alternative Flows:**
   - 2a: If the request cannot be processed (e.g., system error), the administrator is notified.
   - 3a: If the request requires further information, the administrator sends a request for additional details to the developer.
6. **System Operations:**
   - `reviewKeyRequest(requestId: String): KeyRequest`
   - `approveKeyRequest(requestId: String): Void`
   - `denyKeyRequest(requestId: String, reason: String): Void`
   - `requestMoreInfo(requestId: String, developer: Developer, additionalInfo: String): Void`

### UC3: Assign Key to Vault (Security Administrator)

1. **Actors:** Security Administrator
2. **Preconditions:**
   - A key request has been approved.
3. **Postconditions:**
   - The approved key is assigned to a designated key vault.
4. **Main Flow:**
   1. Security administrator receives a notification of an approved key request.
   2. Security administrator selects the appropriate key vault based on the environment (development, staging, production).
   3. Security administrator assigns the key to the selected vault.
5. **Alternative Flows:**
   - 2a: If the selected vault is unavailable, the administrator is notified and must choose another vault.
6. **System Operations:**
   - `assignKeyToVault(keyId: String, vaultId: String): Void`

### UC4: Generate and Store Key (System)

1. **Actors:** System
2. **Preconditions:**
   - A key request has been approved and assigned to a vault.
3. **Postconditions:**
   - Key material is generated and securely stored in the assigned vault.
4. **Main Flow:**
   1. The system generates key material using a hardware security module.
   2. The system securely stores the key material in the assigned vault.
5. **System Operations:**
   - `generateKeyMaterial(keyType: String, algorithm: String): KeyMaterial`
   - `storeKeyMaterial(keyMaterial: KeyMaterial, vaultId: String): Void`

### UC5: Issue Vault Access Token (System)

1. **Actors:** System
2. **Preconditions:**
   - A developer has an approved and assigned key.
3. **Postconditions:**
   - The developer receives a scoped vault access token for key retrieval.
4. **Main Flow:**
   1. The system validates the developer's request for a vault access token.
   2. The system generates a scoped vault access token.
   3. The system sends the vault access token to the developer.
5. **System Operations:**
   - `issueVaultAccessToken(developerId: String): VaultAccessToken`

### UC6: Enforce Key Expiration (System)

1. **Actors:** System
2. **Preconditions:**
   - A key has been assigned to a developer.
3. **Postconditions:**
   - The system enforces mandatory expiration dates for keys based on their algorithm and use case.
4. **Main Flow:**
   1. The system checks the expiration schedule for the assigned key.
   2. If the key is due for expiration, the system notifies the developer and security administrator.
   3. The system prevents further use of the expiring key.
5. **System Operations:**
   - `checkKeyExpiration(keyId: String): ExpirationStatus`
   - `notifyExpiration(developer: Developer, administrator: SecurityAdministrator): Void`

### UC7: Queue Automatic Rotation (System)

1. **Actors:** System
2. **Preconditions:**
   - A key is configured with a rotation schedule.
3. **Postconditions:**
   - The system queues automatic rotation for the key.
4. **Main Flow:**
   1. The system detects that a key is due for rotation according to its schedule.
   2. The system queues the rotation task.
   3. The system performs the rotation at the scheduled time.
5. **System Operations:**
   - `queueAutomaticRotation(keyId: String): Void`

### UC8: Request Early Rotation/Revocation (Developer)

1. **Actors:** Developer
2. **Preconditions:**
   - Developer has an assigned key.
3. **Postconditions:**
   - The system queues early rotation or revocation of the key.
4. **Main Flow:**
   1. Developer submits a request for early rotation or revocation.
   2. The system validates the request against cryptographic policy.
   3. If valid, the system queues the rotation or revocation task.
5. **Alternative Flows:**
   - 2a: If the request cannot be processed (e.g., system error), the developer is notified.
   - 2b: If the request requires further information, the system sends a request to the developer for additional details.
6. **System Operations:**
   - `requestEarlyRotation(keyId: String): Void`
   - `requestKeyRevocation(keyId: String): Void`

### UC9: Review and Approve High-Risk Revocations (Security Administrator)

1. **Actors:** Security Administrator
2. **Preconditions:**
   - A developer has requested the revocation of a key marked as high risk.
3. **Postconditions:**
   - The high-risk revocation request is approved or denied by the security administrator.
4. **Main Flow:**
   1. Security administrator receives a notification of a high-risk revocation request.
   2. Security administrator reviews the request against cryptographic policy.
   3. Security administrator approves or denies the request.
   4. If approved, the system proceeds with the revocation.
5. **Alternative Flows:**
   - 2a: If the request cannot be processed (e.g., system error), the administrator is notified.
   - 2b: If the request requires further information, the administrator is prompted to request additional details from the developer.
6. **System Operations:**
   - `reviewHighRiskRevocationRequest(requestId: String): HighRiskRevocationRequest`
   - `approveHighRiskRevocationRequest(requestId: String): Void`
   - `denyHighRiskRevocationRequest(requestId: String, reason: String): Void`
   - `requestMoreInfoHighRisk(requestId: String, developer: Developer, additionalInfo: String): Void`

### UC10: Invalidate and Notify (System)

1. **Actors:** System
2. **Preconditions:**
   - A key has been revoked.
3. **Postconditions:**
   - The revoked key is invalidated, the revocation list is updated, and affected applications are notified.
4. **Main Flow:**
   1. The system invalidates the revoked key.
   2. The system updates the revocation list.
   3. The system notifies affected applications of the revocation.
5. **System Operations:**
   - `invalidateRevokedKey(keyId: String): Void`
   - `updateRevocationList(keyId: String): Void`
   - `notifyApplications(keyId: String): Void`

### UC11: View Assigned Keys and Logs (Developer)

1. **Actors:** Developer
2. **Preconditions:**
   - Developer is authenticated and authorized to view assigned keys and logs.
3. **Postconditions:**
   - Developer can view assigned keys, expiration dates, usage logs, and pending requests.
4. **Main Flow:**
    1. Developer logs in and accesses the key management interface.
    2. Developer views assigned keys, expiration dates, usage logs, and pending requests.
5. **System Operations:**
   - `viewAssignedKeysAndLogs(developerId: String): KeyView`

### UC12: Manage Cryptographic Policy (Security Administrator)

1. **Actors:** Security Administrator
2. **Preconditions:**
   - Security administrator is authenticated through multi-factor hardware tokens.
3. **Postconditions:**
   - Cryptographic policy is updated or vault partitions are configured.
4. **Main Flow:**
    1. Security administrator accesses the policy management interface.
    2. Security administrator makes changes to the cryptographic policy or configures vault partitions.
    3. Security administrator saves the changes.
5. **System Operations:**
   - `updateCryptographicPolicy(policy: CryptographicPolicy): Void`
   - `configureVaultPartitions(partitions: VaultPartitionConfig): Void`

### UC13: Suspend Developer Access (Security Administrator)

1. **Actors:** Security Administrator
2. **Preconditions:**
   - Security administrator is authenticated through multi-factor hardware tokens.
3. **Postconditions:**
   - Developer access is suspended during a security incident.
4. **Main Flow:**
    1. Security administrator accesses the access control interface.
    2. Security administrator selects the developer to suspend.
    3. Security administrator initiates the suspension.
5. **System Operations:**
   - `suspendDeveloperAccess(developerId: String): Void`

### UC14: Access Audit Information (Auditor)

1. **Actors:** Auditor
2. **Preconditions:**
   - Auditor is authenticated with read-only permissions.
3. **Postconditions:**
   - Auditor can view key operations, logs, policy changes, and administrator actions.
4. **Main Flow:**
    1. Auditor logs in and accesses the audit information interface.
    2. Auditor reviews key operations, logs, policy changes, and administrator actions.
5. **System Operations:**
   - `viewAuditInformation(auditorId: String): AuditData`

### UC15: Maintain Audit Log (System)

1. **Actors:** System
2. **Preconditions:**
   - Any key-related event occurs.
3. **Postconditions:**
   - A tamper-evident audit log with cryptographic timestamps is maintained for all key-related events.
4. **Main Flow:**
    1. The system detects a key-related event.
    2. The system records the event with a cryptographic timestamp in the audit log.
5. **System Operations:**
   - `logEvent(event: KeyEvent): Void`

### UC16: Generate Compliance Reports (System)

1. **Actors:** System
2. **Preconditions:**
   - The end of a compliance period is reached.
3. **Postconditions:**
   - Usage and compliance reports are generated.
4. **Main Flow:**
    1. The system detects the end of the compliance period.
    2. The system compiles usage and compliance data.
    3. The system generates reports.
5. **System Operations:**
   - `generateComplianceReport(): ComplianceReport`

### UC17: Export Audit Logs (System)

1. **Actors:** System
2. **Preconditions:**
   - An external review request is made.
3. **Postconditions:**
   - Audit logs are exported for external review.
4. **Main Flow:**
    1. System receives an external review request.
    2. System prepares audit logs for export.
    3. System sends the exported logs to the requester.
5. **System Operations:**
   - `exportAuditLogs(): AuditLogExport`

### UC18: Ensure Atomic Key Operations (System)

1. **Actors:** System
2. **Preconditions:**
   - A key generation, rotation, or revocation operation is initiated.
3. **Postconditions:**
   - Key operations are completed atomically, ensuring data consistency.
4. **Main Flow:**
    1. System initiates a key operation (generation, rotation, or revocation).
    2. System ensures the operation is completed atomically.
5. **System Operations:**
   - `performAtomicKeyOperation(operationType: KeyOperationType): Void`