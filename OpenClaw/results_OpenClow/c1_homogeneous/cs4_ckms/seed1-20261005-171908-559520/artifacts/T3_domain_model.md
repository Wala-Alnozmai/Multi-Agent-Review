Domain Classes:
  - KeyRequest: keyRequestId, status
  - Key: keyId, material, expirationDate, usageLog, pendingRequests
  - Developer: developerId, identity
  - SecurityAdministrator: administratorId, identity
  - Auditor: auditorId, identity
  - Vault: partition, accessControls
  - HardwareSecurityModule: moduleId, availability

Associations:
  - KeyRequest -- Key: requested (1)
  - Developer -- Key: enrolls in (1)
  - SecurityAdministrator -- KeyRequest: reviews (1)
  - SecurityAdministrator -- Key: revokes (1)
  - Auditor -- Key: monitors (1)
  - Vault -- Key: stores (1)
  - HardwareSecurityModule -- Key: generates (1)

UML Domain Model (PlantUML):
@startuml
class KeyRequest {
  keyRequestId
  status
}

class Key {
  keyId
  material
  expirationDate
  usageLog
  pendingRequests
}

class Developer {
  developerId
  identity
}

class SecurityAdministrator {
  administratorId
  identity
}

class Auditor {
  auditorId
  identity
}

class Vault {
  partition
  accessControls
}

class HardwareSecurityModule {
  moduleId
  availability
}

KeyRequest -- "requested" Key: 1
Developer -- "enrolls in" Key: 1
SecurityAdministrator -- "reviews" KeyRequest: 1
SecurityAdministrator -- "revokes" Key: 1
Auditor -- "monitors" Key: 1
Vault -- "stores" Key: 1
HardwareSecurityModule -- "generates" Key: 1

@enduml