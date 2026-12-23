@startuml

**System Operation: Request a Key**
sequence
  participant "KeyRequest" as kr
  participant "Developer" as dev
  participant "Key" as k
  note "Request a Key"
  kr->>dev: requestKey
  dev->>k: enroll
  k->>kr: keyGenerated
  note "Key generated and stored in Vault"
  Vault->>k: store

**System Operation: Review a Key Request**
sequence
  participant "SecurityAdministrator" as sa
  participant "KeyRequest" as kr
  participant "Key" as k
  note "Review a Key Request"
  sa->>kr: reviewRequest
  kr->>k: requested
  k->>sa: reviewResult
  note "Review result: approved or rejected"
  sa->>kr: approveOrReject

**System Operation: Generate a Key**
sequence
  participant "HardwareSecurityModule" as hsm
  participant "Key" as k
  note "Generate a Key"
  hsm->>k: generateKey
  k->>hsm: keyGenerated
  note "Key generated and stored in Vault"
  Vault->>k: store

**System Operation: Monitor a Key**
sequence
  participant "Auditor" as aud
  participant "Key" as k
  note "Monitor a Key"
  aud->>k: monitor
  k->>aud: monitoringResult
  note "Monitoring result: compliant or non-compliant"
  aud->>k: reportResult

**System Operation: Revoke a Key**
sequence
  participant "SecurityAdministrator" as sa
  participant "Key" as k
  note "Revoke a Key"
  sa->>k: revoke
  k->>sa: revocationResult
  note "Revocation result: successful or failed"
  sa->>k: reportResult

**System Operation: Enroll in a Course**
sequence
  participant "Developer" as dev
  participant "Key" as k
  note "Enroll in a Course"
  dev->>k: enroll
  k->>dev: enrollmentResult
  note "Enrollment result: successful or failed"
  dev->>k: reportResult

@enduml

@startuml

class KeyRequest {
  +keyRequestId: String
  +status: String
  -requestKey(Developer dev): void
  -getStatusLabel(): String
}

class Key {
  +keyId: String
  +material: String
  +expirationDate: Date
  +usageLog: List<String>
  +pendingRequests: List<KeyRequest>
  -enroll(Developer dev): void
  -generate(): void
  -getMaterial(): String
  -getExpirationDate(): Date
  -getUsageLog(): List<String>
  -getPendingRequests(): List<KeyRequest>
}

class Developer {
  +developerId: String
  +identity: String
  -enrollIn(Key key): void
  -getDeveloperId(): String
  -getIdentity(): String
}

class SecurityAdministrator {
  +administratorId: String
  +identity: String
  -review(KeyRequest kr): void
  -revoke(Key key): void
  -getAdministratorId(): String
  -getIdentity(): String
}

class Auditor {
  +auditorId: String
  +identity: String
  -monitor(Key key): void
  -getAuditorId(): String
  -getIdentity(): String
}

class Vault {
  +partition: String
  +accessControls: Map<String, String>
  -store(Key key): void
  -getPartition(): String
  -getAccessControls(): Map<String, String>
}

class HardwareSecurityModule {
  +moduleId: String
  +availability: boolean
  -generate(): void
  -getModuleId(): String
  -getAvailability(): boolean
}

KeyRequest -- "requested" Key: 1
Developer -- "enrolls in" Key: 1
SecurityAdministrator -- "reviews" KeyRequest: 1
SecurityAdministrator -- "revokes" Key: 1
Auditor -- "monitors" Key: 1
Vault -- "stores" Key: 1
HardwareSecurityModule -- "generates" Key: 1

@enduml