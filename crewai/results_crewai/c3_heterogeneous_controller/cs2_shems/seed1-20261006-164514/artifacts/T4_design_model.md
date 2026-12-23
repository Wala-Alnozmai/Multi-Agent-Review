### Part 1 — UML Sequence Diagrams

#### 1.1 Schedule Override Operation

```plantuml
@startuml
hide empty package

package Operation

Resident -> Operation: scheduleOverride(OperationType, AffectedElements)
Operation -> OptimizationStrategy: getOptimizationStrategy()
OptimizationStrategy -> Appliance: optimizes_schedule(AffectedElements)
Appliance -> BatteryStatus: getChargeLevel()
Appliance -> BatteryStatus: getDischargeLevel()
OptimizationStrategy -> GridData: getImportLimit()
OptimizationStrategy -> GridData: getExportLimit()
OptimizationStrategy -> TariffSignals: getTariffPrice()
OptimizationStrategy -> WeatherForecasts: getWeatherForecast()
OptimizationStrategy -> RealTimeData: getGeneration()
OptimizationStrategy -> RealTimeData: getConsumption()
OptimizationStrategy -> RealTimeData: getBatteryStateOfCharge()
OptimizationStrategy -> Anomaly: checkForAnomaly()
OptimizationStrategy -> DailySummaryReport: generateDailySummaryReport()

@enduml

#### 1.2 Preference Update Operation

```plantuml
@startuml
hide empty package

package Operation

Resident -> Preference: updatePreference(Preference)
Preference -> Resident: getResident()

@enduml
```

#### 1.3 Enroll Student in Course

```plantuml
@startuml
hide empty package

package Enrollment

Student -> Registration: getRegistrations()
Registration -> Student: registered
Student -> Enrollment: enroll(Course)
Enrollment -> Student: student
Enrollment -> Course: enrolled_in
Course -> Enrollment: offered

@enduml
```

#### 1.4 Check for Anomalies

```plantuml
@startuml
hide empty package

package Anomaly

Resident -> RealTimeData: getRealTimeData()
RealTimeData -> OptimizationStrategy: checkForAnomaly()

@enduml
```

#### 1.5 Generate Daily Summary Report

```plantuml
@startuml
hide empty package

package Report

Resident -> DailySummaryReport: generateDailySummaryReport()
DailySummaryReport -> Resident: belongs_to

@enduml
```

### Part 2 — Design Class Diagram

```plantuml
@startuml
hide empty package

class Resident {
  - residentId: String
  - name: String
  - email: String
  - password: String
  - preferences: Preference
  - registrations: Registration[]
  - realTimeData: RealTimeData
  - anomalies: Anomaly[]

  + Resident(residentId: String, name: String, email: String, password: String)
  + getResidentId(): String
  + getName(): String
  + getEmail(): String
  + getPassword(): String
  + getPreferences(): Preference
  + getRegistrations(): Registration[]
  + getRealTimeData(): RealTimeData
  + getAnomalies(): Anomaly[]
}

class Preference {
  - resident: Resident
  - comfortPreference: String
  - costPreference: String

  + Preference(resident: Resident, comfortPreference: String, costPreference: String)
  + getResident(): Resident
  + getComfortPreference(): String
  + getCostPreference(): String
}

class RealTimeData {
  - generation: float
  - consumption: float
  - batteryStateOfCharge: float

  + RealTimeData()
  + getGeneration(): float
  + getConsumption(): float
  + getBatteryStateOfCharge(): float
}

class Anomaly {
  - type: String
  - rootCause: String
  - affectedResidentId: String

  + Anomaly(type: String, rootCause: String, affectedResidentId: String)
  + getType(): String
  + getRootCause(): String
  + getAffectedResidentId(): String
}

class OperationType {
  - operationType: String
  - affectedElements: AffectedElements

  + OperationType(operationType: String, affectedElements: AffectedElements)
  + getOperationType(): String
  + getAffectedElements(): AffectedElements
}

class AffectedElements {
  - residentId: String
  - applianceId: String
  - affectedScheduleId: String

  + AffectedElements(residentId: String, applianceId: String, affectedScheduleId: String)
  + getResidentId(): String
  + getApplianceId(): String
  + getAffectedScheduleId(): String
}

class OptimizationStrategy {
  - optimizationStrategy: String
  - appliances: Appliance[]
  - batteryStatus: BatteryStatus
  - gridData: GridData
  - tariffSignals: TariffSignals
  - weatherForecasts: WeatherForecasts

  + OptimizationStrategy(optimizationStrategy: String)
  + getOptimizationStrategy(): String
  + getAppliances(): Appliance[]
  + getBatteryStatus(): BatteryStatus
  + getGridData(): GridData
  + getTariffSignals(): TariffSignals
  + getWeatherForecasts(): WeatherForecasts
}

class Appliance {
  - applianceId: String
  - optimizes_schedule: OptimizationStrategy

  + Appliance(applianceId: String)
  + getApplianceId(): String
  + getOptimizes_schedule(): OptimizationStrategy
}

class BatteryStatus {
  - chargeLevel: float
  - dischargeLevel: float

  + BatteryStatus()
  + getChargeLevel(): float
  + getDischargeLevel(): float
}

class GridData {
  - importLimit: float
  - exportLimit: float

  + GridData()
  + getImportLimit(): float
  + getExportLimit(): float
}

class TariffSignals {
  - tariffPrice: float

  + TariffSignals()
  + getTariffPrice(): float
}

class WeatherForecasts {
  - temperature: float
  - humidity: float

  + WeatherForecasts()
  + getTemperature(): float
  + getHumidity(): float
}

class DailySummaryReport {
  - energySelfSufficiency: float
  - costSaved: float
  - carbonAvoided: float
  - resident: Resident

  + DailySummaryReport(energySelfSufficiency: float, costSaved: float, carbonAvoided: float, resident: Resident)
  + getEnergySelfSufficiency(): float
  + getCostSaved(): float
  + getCarbonAvoided(): float
  + getResident(): Resident
}

class Enrollment {
  - student: Student
  - course: Course
  - enrollmentDate: Date
  - grade: String

  + Enrollment(student: Student, course: Course, enrollmentDate: Date, grade: String)
  + getStudent(): Student
  + getCourse(): Course
  + getEnrollmentDate(): Date
  + getGrade(): String
}

class Registration {
  - resident: Resident
  - enrollments: Enrollment[]

  + Registration(resident: Resident)
  + getResident(): Resident
  + getEnrollments(): Enrollment[]
}

Resident <-- Registration
Resident <-- Preference
Resident *-- RealTimeData
Resident o-- Anomaly
OperationType o-- AffectedElements
DailySummaryReport o-- Resident
TariffSignals o-- OptimizationStrategy
WeatherForecasts o-- OptimizationStrategy
OptimizationStrategy o-- Appliance
OptimizationStrategy o-- BatteryStatus
OptimizationStrategy o-- GridData
Student o-- Enrollment
Student o-- Registration
Course o-- Enrollment
Enrollment o-- Course
Enrollment o-- Student
Enrollment o-- Resident
@enduml
```