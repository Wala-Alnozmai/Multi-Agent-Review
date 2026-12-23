@startuml

**registerForCourse**
autonumber

actor "Resident"
Resident -- "has" preferences : 1
SHEMS -- "optimizes" Appliance : 1..*
SHEMS -- "detects" anomalies : 0..1
SHEMS -- "maintains" audit log : 0..*
SHEMS -- "produces" daily summaries : 0..1
Resident -- "overrides" automatic schedule : 1

Resident -> SHEMS: registerForCourse(courseID: String)
SHEMS -> SHEMS: validateCourseAvailability(courseID: String)
SHEMS -> SHEMS: updateApplianceSchedule(courseID: String)
SHEMS -> Resident: courseRegistrationSuccessful(courseID: String, result: boolean)
Resident -> SHEMS: courseRegistrationFailed(courseID: String, error: String)

@enduml

@startuml

**design class diagram**

class Resident {
  +studentID: String
  +name: String
  +preferences: Preferences
  +overrideAutomaticSchedule: boolean

  +registerForCourse(courseID: String): boolean
  +getStudentID(): String
  +getName(): String
  +getPreferences(): Preferences
  +isOverrideAutomaticSchedule(): boolean
  +setOverrideAutomaticSchedule(override: boolean): void

  Resident(String studentID, String name) {
    this.studentID = studentID
    this.name = name
  }
}

class SHEMS {
  +tariffSignals: List<TariffSignal>
  +controlDecision: ControlDecision
  +energyFlow: EnergyFlow
  +auditLog: List<AuditLogEntry>
  +dailySummaries: List<DailySummary>

  +validateCourseAvailability(courseID: String): boolean
  +updateApplianceSchedule(courseID: String): void
  +courseRegistrationSuccessful(courseID: String, result: boolean): void
  +courseRegistrationFailed(courseID: String, error: String): void

  SHEMS() {
    this.tariffSignals = new ArrayList<TariffSignal>()
    this.auditLog = new ArrayList<AuditLogEntry>()
    this.dailySummaries = new ArrayList<DailySummary>()
  }
}

class Appliance {
  +schedule: Schedule

  +getSchedule(): Schedule
  +setSchedule(schedule: Schedule): void
}

class Preferences {
  +temperature: int
  +lighting: boolean

  +getTemperature(): int
  +getLighting(): boolean
  +setTemperature(temp: int): void
  +setLighting(light: boolean): void
}

@enduml