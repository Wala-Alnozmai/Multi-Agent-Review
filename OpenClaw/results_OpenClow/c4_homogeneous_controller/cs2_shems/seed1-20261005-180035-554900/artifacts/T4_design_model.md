@startuml

## Sequence Diagrams

### Register for Course

```plantuml
@startuml
sequenceDiagram
participant "Resident" as R
participant "SHEMS" as S
participant "EnergyStatus" as E

R->>S: registerForCourse(courseID: String)
alt isCourseAvailable
    S->>R: courseAvailable
    R->>S: confirmCourseRegistration
else courseNotAvailable
    S->>R: courseNotAvailable
end

S->>E: updateEnergyStatus
E->>S: energyStatusUpdated

R->>S: getDailySummaries
S->>R: dailySummaries

@enduml
```

### View Energy Status

```plantuml
@startuml
sequenceDiagram
participant "Resident" as R
participant "SHEMS" as S
participant "EnergyStatus" as E

R->>S: viewEnergyStatus
S->>E: getEnergyStatus
E->>S: energyStatus
S->>R: energyStatus

@enduml
```

### Optimize Appliance Scheduling

```plantuml
@startuml
sequenceDiagram
participant "SHEMS" as S
participant "Resident" as R
participant "EnergyStatus" as E

S->>R: optimizeApplianceScheduling
R->>S: applianceSchedulingOptimized
S->>E: updateEnergyStatus
E->>S: energyStatusUpdated

@enduml
```

### Detect Anomalies

```plantuml
@startuml
sequenceDiagram
participant "SHEMS" as S
participant "Resident" as R
participant "EnergyStatus" as E

S->>R: detectAnomalies
R->>S: anomaliesDetected
S->>E: updateEnergyStatus
E->>S: energyStatusUpdated

@enduml
```

### Maintain Audit Log

```plantuml
@startuml
sequenceDiagram
participant "SHEMS" as S
participant "Resident" as R
participant "EnergyStatus" as E

S->>R: maintainAuditLog
R->>S: auditLogUpdated
S->>E: updateEnergyStatus
E->>S: energyStatusUpdated

@enduml
```

### Produce Daily Summaries

```plantuml
@startuml
sequenceDiagram
participant "SHEMS" as S
participant "Resident" as R
participant "EnergyStatus" as E

S->>R: produceDailySummaries
R->>S: dailySummariesGenerated
S->>E: updateEnergyStatus
E->>S: energyStatusUpdated

@enduml
```

### Override SHEMS

```plantuml
@startuml
sequenceDiagram
participant "Resident" as R
participant "SHEMS" as S
participant "EnergyStatus" as E

R->>S: overrideSHEMS
S->>R: overrideSuccessful
S->>E: updateEnergyStatus
E->>S: energyStatusUpdated

@enduml
```

## Design Class Diagram

```plantuml
@startuml
class Resident {
  +account: String
  +preferences: Preferences
  +comfortTemperatureRange: Range
  +targetTemperature: int
  +maximumElectricitySpendPerDay: int
  +preferredEVChargeBeforeTime: Time

  +registerForCourse(courseID: String): boolean
  +viewEnergyStatus(): EnergyStatus
  +overrideSHEMS(): void
}

class SHEMS {
  +tariffSignals: List<TariffSignal>
  +controlDecision: ControlDecision
  +energyFlow: EnergyFlow
  +auditLog: List<AuditLogEntry>
  +dailySummaries: List<DailySummary>

  +registerForCourse(courseID: String): boolean
  +optimizeApplianceScheduling(): void
  +detectAnomalies(): void
  +maintainAuditLog(): void
  +produceDailySummaries(): void
}

class EnergyStatus {
  +generation: int
  +consumption: int
  +batteryStateOfCharge: int

  +getEnergyStatus(): EnergyStatus
}

class Preferences {
  +temperatureRange: Range
  +electricitySpendLimit: int
  +EVChargeTime: Time
}

@enduml
```

Note: The above sequence diagrams and design class diagram are in PlantUML notation.