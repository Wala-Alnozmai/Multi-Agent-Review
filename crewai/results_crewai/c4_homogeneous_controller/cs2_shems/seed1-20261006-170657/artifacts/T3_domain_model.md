Domain Classes:
  - Resident: account, preferences, comfortTemperatureRange, targetTemperature, maximumElectricitySpendPerDay, preferredEVChargeBeforeTime
  - SHEMS: tariffSignals, controlDecision, energyFlow, auditLog, dailySummaries
  - EnergyStatus: generation, consumption, batteryStateOfCharge

Associations:
  - Resident has preferences: 1
  - Resident views EnergyStatus: 1
  - SHEMS optimizes appliance scheduling: 1..*
  - SHEMS detects anomalies: 0..*
  - SHEMS maintains audit log: 0..*
  - SHEMS produces daily summaries: 0..*
  - Resident overrides SHEMS: 1

UML Domain Model (PlantUML):
@startuml
class Resident
class SHEMS
class EnergyStatus

Resident -- "has" preferences : 1
Resident -- "views" EnergyStatus : 1
SHEMS -- "optimizes" appliance scheduling : 1..*
SHEMS -- "detects" anomalies : 0..*
SHEMS -- "maintains" audit log : 0..*
SHEMS -- "produces" daily summaries : 0..*
Resident -- "overrides" SHEMS : 1

@enduml