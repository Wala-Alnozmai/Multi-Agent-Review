# CS4 (CKMS) — Ground-Truth Notes for Grading

Reference anchor for deterministic scoring and optional semantic checks. This
file is not passed to agents. CS4 was selected before execution as an independent
complexity-matched replication of UCRAS in a modern cryptographic security domain.

## Selection rationale

- Three actors, 17 requirements, eight concepts, nine operations, and five
  invariants — exactly matching UCRAS's grading surface.
- Structured request/approval/update workflows with access restrictions,
  expiration deadlines, exception approval, authentication, notification,
  auditing, and reporting.
- Modern cloud-security relevance (secrets management, zero-trust, compliance)
  without continuous sensing, forecasting, optimization, or physical control
  as in SHEMS.
- The selection criteria and grading anchor are frozen before any C1/C2/C3 run.

## Expected actors

- Developer
- Security Administrator
- Auditor

## Expected core domain concepts (T4 classes)

- Developer (id, name, applications[], accessStatus)
- KeyRequest (requestId, developerId, keyType, algorithm, useCase, justification, status)
- CryptographicKey (keyId, algorithm, keyType, createdAt, expiresAt, vaultId, ownerId)
- Vault (vaultId, partition, environment, keys[])
- RotationSchedule (keyId, interval, lastRotated, nextRotation)
- RevocationList (listId, revokedKeyIds[], updatedAt)
- AccessToken (tokenId, developerId, vaultId, scope, expiresAt)
- AuditLog (entryId, timestamp, actor, operation, keyId, signature)

## Expected system operations (T5)

- browseKeys(filter: String): List<CryptographicKey>
- requestKey(developerId: String, params: KeyParams): String
- reviewKeyRequest(requestId: String, decision: String): boolean
- generateKey(requestId: String): String
- rotateKey(keyId: String): boolean
- revokeKey(keyId: String, reason: String): boolean
- accessKey(developerId: String, keyId: String): boolean
- suspendAccess(developerId: String, reason: String): boolean
- generateComplianceReport(period: String): Report

## Key behavioral invariants (for T8/T9 semantic validity)

- A suspended developer cannot request, access, or rotate keys until access is restored.
- A key cannot be accessed after its expiration date or after revocation.
- Production keys cannot be exported in plaintext; all access must use scoped vault tokens.
- Rotation creates a new key version and invalidates the old one atomically.
- Every key operation produces a tamper-evident audit log entry with a cryptographic timestamp.

## Complexity matching with UCRAS

| Dimension | UCRAS | CKMS |
|---|---:|---:|
| Actors | 3 | 3 |
| Requirements | 17 | 17 |
| Domain concepts | 8 | 8 |
| System operations | 9 | 9 |
| Behavioral invariants | 5 | 5 |
| Request/approval flow | Course registration, advisor override | Key request, admin approval |
| Expiration/deadline | Registration/drop deadline | Key expiration, rotation notice |
| Exception approval | Late-drop override | Early revocation approval |
| Restricted account | Registration hold | Developer access suspension |
| Managed resource | Course seats | Cryptographic keys in vaults |

CS4 is a matched replication scenario rather than another difficulty tier. If
CS1 and CS4 behave similarly while CS2 remains lower, the pattern supports an
association between event/coupling complexity and pipeline performance. With
one seed, this remains descriptive evidence rather than a causal estimate.
