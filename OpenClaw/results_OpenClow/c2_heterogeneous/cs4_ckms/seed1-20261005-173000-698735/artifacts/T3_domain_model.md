Domain Classes:
- Developer
- SecurityAdministrator
- Key
- Vault
- KeyRequest
- KeyMaterial
- VaultAccessToken
- CryptographicPolicy
- AuditRecord
- ComplianceReport
- ExportFormat

Associations:
- Developer -- Key : has
- SecurityAdministrator -- KeyRequest : reviews
- Key -- Vault : assigned to
- KeyRequest -- Key : for
- Key -- KeyMaterial : contains
- Key -- AuditRecord : related to
- KeyRequest -- AuditRecord : related to
- CryptographicPolicy -- SecurityAdministrator : manages
- SecurityAdministrator -- Vault : configures
- Developer -- KeyRequest : submits
- KeyRequest -- Key : requests
- Key -- ExpirationStatus : has
- Key -- PendingKeyRequest : has
- System -- Key : generates
- System -- VaultAccessToken : issues
- System -- Key : enforces expiration
- System -- Key : queues rotation
- System -- Key : performs rotation
- System -- Key : requests early rotation/revocation
- System -- HighRiskRevocationRequest : reviews
- System -- Key : invalidates
- System -- AuditRecord : maintains
- System -- ComplianceReport : generates
- System -- Byte[] : exports
- System -- KeyOperation : performs

UML Domain Model (PlantUML):
@startuml
class Developer
class SecurityAdministrator
class Key
class Vault
class KeyRequest
class KeyMaterial
class VaultAccessToken
class CryptographicPolicy
class AuditRecord
class ComplianceReport
class ExportFormat

Developer -- Key : has
SecurityAdministrator -- KeyRequest : reviews
Key -- Vault : assigned to
Key -- KeyRequest : for
Key -- KeyMaterial : contains
Key -- AuditRecord : related to
KeyRequest -- AuditRecord : related to
CryptographicPolicy -- SecurityAdministrator : manages
SecurityAdministrator -- Vault : configures
Developer -- KeyRequest : submits
KeyRequest -- Key : requests
Key -- ExpirationStatus
Key -- PendingKeyRequest
System -- Key : generates
System -- VaultAccessToken : issues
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