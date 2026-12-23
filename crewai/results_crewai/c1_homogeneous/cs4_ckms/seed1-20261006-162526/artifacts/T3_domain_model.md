Domain Classes:
  - Developer: account, keyRequestId
  - Security Administrator: account
  - Auditor: account
  - Key: keyId, keyMaterial, status
  - Key Request: requestId, status
  - Vault: keyId, keyMaterial, status

Associations:
  - Developer -- requestsKey : 1
  - Security Administrator -- reviewsKeyRequest : 1
  - Auditor -- reviewsKeyOperations : 1
  - Key -- belongsTo : 1
  - Key Request -- hasStatus : 1
  - Vault -- stores : 1..*

UML Domain Model (PlantUML):
@startuml
class Developer
class SecurityAdministrator
class Auditor
class Key
class KeyRequest
class Vault

Developer -- requestsKey : 1
SecurityAdministrator -- reviewsKeyRequest : 1
Auditor -- reviewsKeyOperations : 1
Key -- belongsTo : 1
KeyRequest -- hasStatus : 1
Vault -- stores : 1..*

@enduml