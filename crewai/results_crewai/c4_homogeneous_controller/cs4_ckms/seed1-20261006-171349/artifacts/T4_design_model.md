@startuml
sequence
  participant "KeyRequest" as kr
  participant "KeyMaterial" as km
  participant "Key" as k
  participant "Credential" as c
  participant "CryptographicPolicy" as cp
  participant "AuditLog" as al
  participant "Vault" as v
  participant "Developer" as d
  participant "SecurityAdministrator" as sa
  participant "Auditor" as au

  note "Generate Key Material"
  kr->>km: generateKeyMaterial()
  km->>k: generateKey()
  k->>c: issueCredential()
  c->>d: belongsTo()
  k->>v: storeKey()
  v->>al: logAudit()

@enduml

@startuml
sequence
  participant "KeyRequest" as kr
  participant "KeyMaterial" as km
  participant "Key" as k
  participant "Credential" as c
  participant "CryptographicPolicy" as cp
  participant "AuditLog" as al
  participant "Vault" as v
  participant "Developer" as d
  participant "SecurityAdministrator" as sa
  participant "Auditor" as au

  note "Request Key"
  d->>kr: requestKey()
  kr->>km: generateKeyMaterial()
  km->>k: generateKey()
  k->>c: issueCredential()
  c->>d: belongsTo()
  k->>v: storeKey()
  v->>al: logAudit()

@enduml

@startuml
sequence
  participant "KeyRequest" as kr
  participant "KeyMaterial" as km
  participant "Key" as k
  participant "Credential" as c
  participant "CryptographicPolicy" as cp
  participant "AuditLog" as al
  participant "Vault" as v
  participant "Developer" as d
  participant "SecurityAdministrator" as sa
  participant "Auditor" as au

  note "Review Key Request"
  sa->>kr: reviewKeyRequest()
  kr->>km: generateKeyMaterial()
  km->>k: generateKey()
  k->>c: issueCredential()
  c->>d: belongsTo()
  k->>v: storeKey()
  v->>al: logAudit()

@enduml

@startuml
sequence
  participant "KeyRequest" as kr
  participant "KeyMaterial" as km
  participant "Key" as k
  participant "Credential" as c
  participant "CryptographicPolicy" as cp
  participant "AuditLog" as al
  participant "Vault" as v
  participant "Developer" as d
  participant "SecurityAdministrator" as sa
  participant "Auditor" as au

  note "Audit Key Request"
  au->>kr: auditKeyRequest()
  kr->>km: generateKeyMaterial()
  km->>k: generateKey()
  k->>c: issueCredential()
  c->>d: belongsTo()
  k->>v: storeKey()
  v->>al: logAudit()

@enduml

@startuml
class KeyRequest {
  +keyRequestId: String
  +status: String
  -registerForCourse(courseID: String): boolean
  -generateKeyMaterial(): void
  -requestKey(): void
  -reviewKeyRequest(): void
  -auditKeyRequest(): void
}

class KeyMaterial {
  +keyMaterial: String
  -generateKey(): void
}

class Key {
  +keyId: String
  +status: String
  -issueCredential(): void
  -storeKey(): void
}

class Credential {
  +credentialId: String
  -belongsTo(): void
}

class CryptographicPolicy {
  +policyId: String
  +policyName: String
  +policyDescription: String
  -appliesTo(): void
}

class AuditLog {
  +logId: String
  +logEntry: String
  +timestamp: String
  -logAudit(): void
}

class Vault {
  +vaultId: String
  +accessControl: String
  -logs(): void
}

class Developer {
  +developerId: String
  -requestKey(): void
  -belongsTo(): void
}

class SecurityAdministrator {
  +securityAdministratorId: String
  -reviewKeyRequest(): void
}

class Auditor {
  +auditorId: String
  -auditKeyRequest(): void
}

KeyRequest -- KeyMaterial : generates
KeyMaterial -- Key : generates
Key -- Credential : issues
Credential -- Developer : belongsTo
CryptographicPolicy -- Vault : appliesTo
Vault -- AuditLog : logs
Key -- Vault : stores
KeyRequest -- Developer : requestedBy
KeyRequest -- SecurityAdministrator : reviewedBy
KeyRequest -- Auditor : reviewedBy
@enduml