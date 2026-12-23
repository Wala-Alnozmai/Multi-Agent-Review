### Part 1 — UML Sequence Diagrams

#### 1.1. Develop Key (Developer develops Key)

```plantuml
@startuml
hide empty package

package Developer {
  Developer(developer)
}

package Key {
  Key(key)
}

Developer(developer) -> Key(key): develop(keyType: String, algorithm: String, intendedUse: String, rotationSchedule: String, expirationDate: String)
Key(key) -- Developer(developer): develops
@enduml
```

#### 1.2. Review Key Request (SecurityAdministrator reviews KeyRequest)

```plantuml
@startuml
hide empty package

package SecurityAdministrator {
  SecurityAdministrator(administrator)
}

package KeyRequest {
  KeyRequest(keyRequest)
}

SecurityAdministrator(administrator) -> KeyRequest(keyRequest): review()
KeyRequest(keyRequest) -- SecurityAdministrator(administrator): reviews
@enduml
```

#### 1.3. Associate KeyRequest with Key (KeyRequest associates with Key)

```plantuml
@startuml
hide empty package

package KeyRequest {
  KeyRequest(keyRequest)
}

package Key {
  Key(key)
}

KeyRequest(keyRequest) -> Key(key): associate()
Key(key) -- KeyRequest(keyRequest): associated
@enduml
```

#### 1.4. Assign Key to Vault (Key assigned to Vault)

```plantuml
@startuml
hide empty package

package Key {
  Key(key)
}

package Vault {
  Vault(vault)
}

Key(key) -> Vault(vault): assign(vaultId: String)
Vault(vault) -- Key(key): assigned
@enduml
```

#### 1.5. Encrypt Key with KeyMaterial (Key encrypted with KeyMaterial)

```plantuml
@startuml
hide empty package

package Key {
  Key(key)
}

package KeyMaterial {
  KeyMaterial(keyMaterial)
}

Key(key) -> KeyMaterial(keyMaterial): encrypt(keyMaterialId: String)
KeyMaterial(keyMaterial) -- Key(key): encryptedWith
@enduml
```

#### 1.6. Comply KeyEvent with CryptographicPolicy (KeyEvent complies with CryptographicPolicy)

```plantuml
@startuml
hide empty package

package KeyEvent {
  KeyEvent(keyEvent)
}

package CryptographicPolicy {
  CryptographicPolicy(policy)
}

KeyEvent(keyEvent) -> CryptographicPolicy(policy): comply()
CryptographicPolicy(policy) -- KeyEvent(keyEvent): compliesWith
@enduml
```

#### 1.7. Include Key in ComplianceReport (Key included in ComplianceReport)

```plantuml
@startuml
hide empty package

package Key {
  Key(key)
}

package ComplianceReport {
  ComplianceReport(report)
}

Key(key) -> ComplianceReport(report): include()
ComplianceReport(report) -- Key(key): includedIn
@enduml
```

#### 1.8. Record Key in AuditData (Key recorded in AuditData)

```plantuml
@startuml
hide empty package

package Key {
  Key(key)
}

package AuditData {
  AuditData(data)
}

Key(key) -> AuditData(data): record()
AuditData(data) -- Key(key): recordedIn
@enduml
```

#### 1.9. Prepare for AuditLogExport (Key included in AuditLogExport)

```plantuml
@startuml
hide empty package

package Key {
  Key(key)
}

package AuditLogExport {
  AuditLogExport(export)
}

Key(key) -> AuditLogExport(export): prepareForExport()
AuditLogExport(export) -- Key(key): includedIn
@enduml
```

#### 1.10. Generate KeyEvent (KeyRequest generates KeyEvent)

```plantuml
@startuml
hide empty package

package KeyRequest {
  KeyRequest(keyRequest)
}

package KeyEvent {
  KeyEvent(keyEvent)
}

KeyRequest(keyRequest) -> KeyEvent(keyEvent): generate()
KeyEvent(keyEvent) -- KeyRequest(keyRequest): generates
@enduml
```

#### 1.11. Affect Key by KeyEvent (Key affected by KeyEvent)

```plantuml
@startuml
hide empty package

package KeyEvent {
  KeyEvent(keyEvent)
}

package Key {
  Key(key)
}

KeyEvent(keyEvent) -> Key(key): affect()
Key(key) -- KeyEvent(keyEvent): affects
@enduml
```

#### 1.12. Define VaultPartitionConfig (CryptographicPolicy defines VaultPartitionConfig)

```plantuml
@startuml
hide empty package

package CryptographicPolicy {
  CryptographicPolicy(policy)
}

package VaultPartitionConfig {
  VaultPartitionConfig(config)
}

CryptographicPolicy(policy) -> VaultPartitionConfig(config): define()
VaultPartitionConfig(config) -- CryptographicPolicy(policy): defines
@enduml
```

#### 1.13. Manage VaultPartitionConfig (SecurityAdministrator manages VaultPartitionConfig)

```plantuml
@startuml
hide empty package

package SecurityAdministrator {
  SecurityAdministrator(administrator)
}

package VaultPartitionConfig {
  VaultPartitionConfig(config)
}

SecurityAdministrator(administrator) -> VaultPartitionConfig(config): manage()
VaultPartitionConfig(config) -- SecurityAdministrator(administrator): managedBy
@enduml
```

#### 1.14. Suspend Developer (SecurityAdministrator suspends Developer)

```plantuml
@startuml
hide empty package

package SecurityAdministrator {
  SecurityAdministrator(administrator)
}

package Developer {
  Developer(developer)
}

SecurityAdministrator(administrator) -> Developer(developer): suspend()
Developer(developer) -- SecurityAdministrator(administrator): suspendedBy
@enduml
```

#### 1.15. Enroll Student in Course (Student enrolls in Course)

```plantuml
@startuml
hide empty package

package Student {
  Student(student)
}

package Course {
  Course(course)
}

Student(student) -> Course(course): enroll(courseId: String)
Course(course) -- Student(student): enrolls
@enduml
```

#### 1.16. Register Student for Course (Registration registers Student for Course)

```plantuml
@startuml
hide empty package

package Registration {
  Registration(registration)
}

package Student {
  Student(student)
}

package Course {
  Course(course)
}

Student(student) -> Registration(registration): register(student: Student, course: Course)
Registration(registration) -- Student(student): registeredBy
Registration(registration) -- Course(course): enrolledIn
@enduml
```

### Part 2 — Design Class Diagram

```plantuml
@startuml

class Developer {
  -developerId: String
  -name: String
  -email: String

  +Developer(developerId: String, name: String, email: String)
  +develop(keyType: String, algorithm: String, intendedUse: String, rotationSchedule: String, expirationDate: String): Key
}

class SecurityAdministrator {
  -administratorId: String
  -name: String
  -email: String

  +SecurityAdministrator(administratorId: String, name: String, email: String)
  +review(): KeyRequest
  +suspend(): Developer
  +manage(): VaultPartitionConfig
}

class Key {
  -keyId: String
  -keyType: String
  -algorithm: String
  -intendedUse: String
  -rotationSchedule: String
  -expirationDate: String
  -vault: Vault
  -keyMaterial: KeyMaterial
  -complianceReports: List<ComplianceReport>
  -auditData: List<AuditData>
  -auditLogExports: List<AuditLogExport>
  -keyEvents: List<KeyEvent>
  -cryptographicPolicy: CryptographicPolicy
  -expirationStatus: ExpirationStatus

  +Key(keyId: String, keyType: String, algorithm: String, intendedUse: String, rotationSchedule: String, expirationDate: String, vault: Vault, keyMaterial: KeyMaterial, cryptographicPolicy: CryptographicPolicy): void
  +associate(): KeyRequest
  +assign(vaultId: String): Vault
  +encrypt(keyMaterialId: String): KeyMaterial
  +comply(): CryptographicPolicy
  +include(): ComplianceReport
  +record(): AuditData
  +prepareForExport(): AuditLogExport
  +generate(): KeyEvent
  +affect(): KeyEvent
  +getExpirationStatus(): ExpirationStatus
}

class Vault {
  -vaultId: String
  -environment: String
  -keys: List<Key>

  +Vault(vaultId: String, environment: String)
  +assign(key: Key): void
}

class KeyMaterial {
  -keyMaterialId: String
  -keyMaterial: String

  +KeyMaterial(keyMaterialId: String, keyMaterial: String)
  +encrypt(key: Key): void
}

class KeyRequest {
  -keyRequestId: String
  -key: Key
  -keyEvent: KeyEvent

  +KeyRequest(keyRequestId: String)
  +associate(): Key
  +generate(): KeyEvent
}

class CryptographicPolicy {
  -policyId: String
  -keyType: String
  -algorithm: String
  -intendedUse: String
  -rotationSchedule: String
  -expirationDuration: int
  -vaultPartitionConfig: VaultPartitionConfig

  +CryptographicPolicy(policyId: String, keyType: String, algorithm: String, intendedUse: String, rotationSchedule: String, expirationDuration: int, vaultPartitionConfig: VaultPartitionConfig): 

class VaultPartitionConfig {
  -partitionId: String
  -vaultId: String
  -partitionName: String

  +VaultPartitionConfig(partitionId: String, vaultId: String, partitionName: String)
}

class ComplianceReport {
  -reportId: String
  -key: Key

  +ComplianceReport(reportId: String)
  +include(key: Key): void
}

class AuditData {
  -dataId: String
  -key: Key

  +AuditData(dataId: String)
  +record(key: Key): void
}

class AuditLogExport {
  -exportId: String
  -keys: List<Key>

  +AuditLogExport(exportId: String)
  +prepareForExport(): void
}

class KeyEvent {
  -eventId: String
  -eventType: String
  -timestamp: String
  -key: Key

  +KeyEvent(eventId: String, eventType: String, timestamp: String)
  +compliesWith(cryptographicPolicy: CryptographicPolicy): void
  +affects(key: Key): void
}

class ExpirationStatus {
  -statusId: String
  -key: Key

  +ExpirationStatus(statusId: String)
  +getExpirationStatus(): boolean
}

class Course {
  -courseId: String
  -courseName: String
  -credits: int
  -students: List<Student>

  +Course(courseId: String, courseName: String, credits: int)
  +enrolls(student: Student): void
}

class Student {
  -studentId: String
  -name: String
  -email: String
  -studentNumber: String
  -registrations: List<Registration>

  +Student(studentId: String, name: String, email: String, studentNumber: String)
}

class Registration {
  -registrationId: String
  -student: Student
  -course: Course
  -registrationDate: String

  +Registration(registrationId: String)
  +register(student: Student, course: Course): void
}

Key -- ExpirationStatus: hasExpiration (1, 1)
Course -- Student: enrolls (1, 0..*)
Registration -- Course: enrolledIn (1, 1)
Registration -- Student: registeredBy (1, 1)
```