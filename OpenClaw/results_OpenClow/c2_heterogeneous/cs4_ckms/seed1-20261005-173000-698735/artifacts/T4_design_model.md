**Part 1 — UML Sequence Diagrams**

1. Key Generation
```plantuml
@startuml
hide empty instance

participant System as Sys
participant Key as Key

Sys -> Sys: generateKey()
Sys -> Key: Key(keyID: String, keyMaterial: KeyMaterial, expirationStatus: ExpirationStatus, vault: Vault)
Sys -> Key: assignVault(vault: Vault)
Sys -> Key: generateVaultAccessToken(vaultAccessToken: VaultAccessToken)
Sys -> Key: enforceExpiration()
Sys -> Key: queueRotation()
Sys -> Key: performRotation()
Sys -> Key: requestEarlyRotationRevocation()
Sys -> Key: invalidate()
Sys -> Key: maintainAuditRecord(auditRecord: AuditRecord)
Sys -> Key: generateComplianceReport(complianceReport: ComplianceReport)
Sys -> Key: exportKey(exportFormat: ExportFormat, byteArray: Byte[])
@enduml
```

2. Key Request Submission
```plantuml
@startuml
hide empty instance

participant Developer as Dev
participant System as Sys
participant KeyRequest as KeyReq
participant Key as Key
participant AuditRecord as AuditRecord

Dev -> Dev: new KeyRequest(keyRequestID: String, developer: Developer, key: Key)
Dev -> KeyReq: submit()
Sys -> KeyReq: review(keyRequest: KeyRequest, securityAdministrator: SecurityAdministrator)
Sys -> KeyReq: approve()
Sys -> KeyReq: generateKeyRequest()
Sys -> KeyReq: requestKey(key: Key)
Sys -> KeyReq: maintainAuditRecord(auditRecord: AuditRecord)
Sys -> KeyReq: generateComplianceReport(complianceReport: ComplianceReport)
@enduml
```

3. Key Revocation/Revocation Request
```plantuml
@startuml
hide empty instance

participant System as Sys
participant HighRiskRevocationRequest as HighRiskReq
participant Key as Key
participant AuditRecord as AuditRecord

HighRiskReq -> HighRiskReq: new HighRiskRevocationRequest(highRiskRevocationID: String, key: Key)
HighRiskReq -> HighRiskReq: submit()
Sys -> HighRiskReq: review(highRiskRevocationRequest: HighRiskRevocationRequest, securityAdministrator: SecurityAdministrator)
Sys -> HighRiskReq: approve()
Sys -> Key: invalidate(key: Key)
Sys -> AuditRecord: maintainAuditRecord(auditRecord: AuditRecord)
@enduml
```

**Part 2 — Design Class Diagram**

```plantuml
@startuml
!define COLOR_SYSTEM #0099CC
!define COLOR_DEVELOPER #FF6347
!define COLOR_SECURITYADMINISTRATOR #3CB371
!define COLOR_KEY #F08080
!define COLOR_VAULT #99CCFF
!define COLOR_KEYREQUEST #FFA500
!define COLOR_KEYMATERIAL #FFD700
!define COLOR_VAULTACCESSTOKEN #FF69B4
!define COLOR_CRYPTOGRAPHICPOLICY #FFC300
!define COLOR_AUDITRECORD #FF8C00
!define COLOR_COMPLIANCEREPORT #FFD700
!define COLOR_EXPORTFORMAT #FF69B4
!define COLOR_BYTE #99CCFF
!define COLOR_KEYOPERATION #FFA500

class Developer {
  -developerID: String
  +Developer(developerID: String)
  +getDeveloperID(): String
  +setDeveloperID(developerID: String)
  -keyRequests: List[KeyRequest]
  +submitKeyRequest(key: Key): KeyRequest
}

class SecurityAdministrator {
  -securityAdministratorID: String
  +SecurityAdministrator(securityAdministratorID: String)
  +getSecurityAdministratorID(): String
  +setSecurityAdministratorID(securityAdministratorID: String)
  -cryptographicPolicy: CryptographicPolicy
  +getCryptographicPolicy(): CryptographicPolicy
  +setCryptographicPolicy(cryptographicPolicy: CryptographicPolicy)
  -vaults: List[Vault]
  +configureVault(vault: Vault): Vault
  -keyRequests: List[KeyRequest]
  +review(keyRequest: KeyRequest): boolean
  +approve(): void
  +generateKeyRequest(): KeyRequest
  +maintainAuditRecord(auditRecord: AuditRecord): void
  +generateComplianceReport(): ComplianceReport
}

class Key {
  -keyID: String
  -keyMaterial: KeyMaterial
  -expirationStatus: ExpirationStatus
  -vault: Vault
  -vaultAccessToken: VaultAccessToken
  -pendingKeyRequests: List[KeyRequest]
  -auditRecords: List[AuditRecord]
  -complianceReports: List[ComplianceReport]
  +Key(keyID: String, keyMaterial: KeyMaterial, expirationStatus: ExpirationStatus, vault: Vault)
  +getID(): String
  +setID(keyID: String)
  +getVault(): Vault
  +setVault(vault: Vault)
  +getVaultAccessToken(): VaultAccessToken
  +setVaultAccessToken(vaultAccessToken: VaultAccessToken)
  +getExpirationStatus(): ExpirationStatus
  +setExpirationStatus(expirationStatus: ExpirationStatus)
  +getPendingKeyRequests(): List[KeyRequest]
  +addPendingKeyRequest(keyRequest: KeyRequest): void
  +removePendingKeyRequest(keyRequest: KeyRequest): void
  +getAuditRecords(): List[AuditRecord]
  +addAuditRecord(auditRecord: AuditRecord): void
  +removeAuditRecord(auditRecord: AuditRecord): void
  +getComplianceReports(): List[ComplianceReport]
  +addComplianceReport(complianceReport: ComplianceReport): void
  +removeComplianceReport(complianceReport: ComplianceReport): void
  +generateKey(): void
  +assignVault(vault: Vault): void
  +generateVaultAccessToken(vaultAccessToken: VaultAccessToken): VaultAccessToken
  +enforceExpiration(): void
  +queueRotation(): void
  +performRotation(): void
  +requestEarlyRotationRevocation(): void
  +invalidate(): void
  +maintainAuditRecord(auditRecord: AuditRecord): void
  +generateComplianceReport(complianceReport: ComplianceReport): ComplianceReport
  +exportKey(exportFormat: ExportFormat, byteArray: Byte[]): Byte[]
  +performKeyOperation(keyOperation: KeyOperation): void
}

class Vault {
  -vaultID: String
  +Vault(vaultID: String)
  +getID(): String
  +setID(vaultID: String)
  -keys: List[Key]
  +getKeys(): List[Key]
  +addKey(key: Key): void
  +removeKey(key: Key): void
  +configure(securityAdministrator: SecurityAdministrator): void
}

class KeyRequest {
  -keyRequestID: String
  -developer: Developer
  -key: Key
  -securityAdministrator: SecurityAdministrator
  -auditRecords: List[AuditRecord]
  +KeyRequest(keyRequestID: String, developer: Developer, key: Key)
  +getID(): String
  +setID(keyRequestID: String)
  +getDeveloper(): Developer
  +getDeveloperID(): String
  +getDeveloperName(): String
  +getKey(): Key
  +getKeyID(): String
  +getKeyName(): String
  +getSecurityAdministrator(): SecurityAdministrator
  +getSecurityAdministratorID(): String
  +getSecurityAdministratorName(): String
  +getAuditRecords(): List[AuditRecord]
  +addAuditRecord(auditRecord: AuditRecord): void
  +removeAuditRecord(auditRecord: AuditRecord): void
  +submit(): void
  +approve(): void
  +generateKeyRequest(): void
  +requestKey(key: Key): void
  +maintainAuditRecord(auditRecord: AuditRecord): void
  +generateComplianceReport(): ComplianceReport
}

class KeyMaterial {
  -keyMaterialID: String
  +KeyMaterial(keyMaterialID: String)
  +getID(): String
  +setID(keyMaterialID: String)
}

class VaultAccessToken {
  -vaultAccessTokenID: String
  +VaultAccessToken(vaultAccessTokenID: String)
  +getID(): String
  +setID(vaultAccessTokenID: String)
}

class CryptographicPolicy {
  -cryptographicPolicyID: String
  +CryptographicPolicy(cryptographicPolicyID: String)
  +getID(): String
  +setID(cryptographicPolicyID: String)
  -securityAdministrator: SecurityAdministrator
  +getSecurityAdministrator(): SecurityAdministrator
  +setSecurityAdministrator(securityAdministrator: SecurityAdministrator)
}

class AuditRecord {
  -auditRecordID: String
  -key: Key
  +AuditRecord(auditRecordID: String, key: Key)
  +getID(): String
  +setID(auditRecordID: String)
  +getKey(): Key
  +getKeyID(): String
}

class ComplianceReport {
  -complianceReportID: String
  +ComplianceReport(complianceReportID: String)
  +getID(): String
  +setID(complianceReportID: String)
}

class ExportFormat {
  -exportFormatID: String
  +ExportFormat(exportFormatID: String)
  +getID(): String
  +setID(exportFormatID: String)
}

class Byte {
  -byteArray: List[Byte]
  +Byte()
  +getByteArray(): List[Byte]
  +setByteArray(byteArray: List[Byte])
}

class KeyOperation {
  -keyOperationID: String
  +KeyOperation(keyOperationID: String)
  +getID(): String
  +setID(keyOperationID: String)
}

Key -- Developer
SecurityAdministrator -- KeyRequest
Key -- Vault
Key -- KeyRequest
Key -- KeyMaterial
Key -- AuditRecord
KeyRequest -- AuditRecord
CryptographicPolicy -- SecurityAdministrator
SecurityAdministrator -- Vault
Developer -- KeyRequest
KeyRequest -- Key
Key -- ExpirationStatus
Key -- PendingKeyRequest
System -- Key
System -- VaultAccessToken
System -- Key : generates
System -- Key : enforces expiration
System -- Key : queues rotation
System -- Key : performs rotation
System -- Key : requests early rotation/revocation
System -- HighRiskRevocationRequest : reviews
System -- Key : invalidates
System -- AuditRecord : maintains
System -- ComplianceReport : generates
System -- Byte[] : exports
System -- KeyOperation : performs
@enduml
```