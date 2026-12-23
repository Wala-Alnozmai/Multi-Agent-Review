Domain Classes:
- Resident: name, email, password, residentId
- Course: name, startDate, endDate, credits
- Student: name, email, password, studentId, enrollments
- Enrollment: student, course, enrollmentDate, grade
- Registration: resident, enrollments
- Preference: resident, comfortPreference, costPreference
- RealTimeData: generation, consumption, batteryStateOfCharge
- Anomaly: type, rootCause, affectedResidentId
- OperationType: scheduleOverride, preferenceUpdate
- AffectedElements: residentId, applianceId, affectedScheduleId
- DailySummaryReport: energySelfSufficiency, costSaved, carbonAvoided, residentId
- TariffSignals: tariffPrice
- WeatherForecasts: temperature, humidity
- OptimizationStrategy: strategy
- BatteryStatus: chargeLevel, dischargeLevel
- GridData: exportLimit, importLimit

Associations:
- Resident -- Registration : has_registration (1, 1)
- Resident -- Preference : has_preference (1, 1)
- Resident -- RealTimeData : monitors (1, 0..*)
- Resident -- Anomaly : affected_by (0..*, 1)
- OperationType -- AffectedElements : affects (1, 1)
- DailySummaryReport -- Resident : belongs_to (1, 1)
- TariffSignals -- OptimizationStrategy : uses (1, 1)
- WeatherForecasts -- OptimizationStrategy : uses (1, 1)
- OptimizationStrategy -- Appliance : optimizes_schedule (1, *)
- OptimizationStrategy -- BatteryStatus : applies_strategy (1, 1)
- OptimizationStrategy -- GridData : applies_strategy (1, 1)
- Student -- Enrollment : enrolled_in (1, 0..*)
- Student -- Registration : registered (0..*, 1)
- Course -- Enrollment : offered (1, 0..*)
- Enrollment -- Course : enrolled_in (1, 1)

UML Domain Model (PlantUML):
@startuml
class Resident
class Course
class Student
class Enrollment
class Registration
class Preference
class RealTimeData
class Anomaly
class OperationType
class AffectedElements
class DailySummaryReport
class TariffSignals
class WeatherForecasts
class OptimizationStrategy
class BatteryStatus
class GridData

Resident -- Registration : has_registration
Resident -- Preference : has_preference
Resident -- RealTimeData : monitors
Resident -- Anomaly : affected_by
OperationType -- AffectedElements : affects
DailySummaryReport -- Resident : belongs_to
TariffSignals -- OptimizationStrategy : uses
WeatherForecasts -- OptimizationStrategy : uses
OptimizationStrategy -- Appliance : optimizes_schedule
OptimizationStrategy -- BatteryStatus : applies_strategy
OptimizationStrategy -- GridData : applies_strategy
Student -- Enrollment : enrolled_in
Student -- Registration : registered
Course -- Enrollment : offered
Enrollment -- Course : enrolled_in
Enrollment -- Student : student
@enduml