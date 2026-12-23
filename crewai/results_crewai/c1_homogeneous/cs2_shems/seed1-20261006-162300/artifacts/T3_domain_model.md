Domain Classes:
  - Resident: account, preferences
  - SHEMS: preferences, tariffSignals, controlDecision, energyFlow
  - Appliance: schedule

Associations:
  - Resident has preferences: 1
  - SHEMS optimizes appliance scheduling: 1..*
  - SHEMS detects anomalies: 0..1
  - SHEMS maintains audit log: 0..*
  - SHEMS produces daily summaries: 0..1
  - Resident overrides automatic schedule: 1

UML Domain Model (PlantUML):
@startuml
class Resident
class SHEMS
class Appliance

Resident -- "has" preferences : 1
SHEMS -- "optimizes" Appliance : 1..*
SHEMS -- "detects" anomalies : 0..1
SHEMS -- "maintains" audit log : 0..*
SHEMS -- "produces" daily summaries : 0..1
Resident -- "overrides" automatic schedule : 1

@enduml