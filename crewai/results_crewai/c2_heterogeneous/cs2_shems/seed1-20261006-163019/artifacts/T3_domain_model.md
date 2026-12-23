Domain Classes:
- Resident: residentId, password
- Appliance: applianceId, name
- Schedule: scheduleId, startTime, endTime
- TariffSignal: tariffSignalId, time, price
- SolarGenerationForecast: forecastId, time, generation
- EnergyData: energyDataId, consumption, generation, timestamp
- Anomaly: anomalyId, type, severity, timestamp
- ControlDecision: decisionId, applianceId, command, timestamp
- EnergyFlow: energyFlowId, applianceId, energy, direction, timestamp
- OptimizedSchedule: optimizedScheduleId, applianceId, startTime, endTime
- ResidentPreferences: residentId, targetTempRange, maxDailySpend, evChargeBefore
- TariffAPIConnection: connectionId, utilityId, url
- WeatherForecastServiceConnection: connectionId, weatherServiceId, url
- HomeBattery: batteryId, capacity, stateOfCharge
- PowerSource: powerSourceId, name
- PowerSink: powerSinkId, name

Associations:
- Resident -- Schedule : has_schedule (1, 0..*)
- Resident -- OptimizedSchedule : has_optimized_schedule (1, 0..*)
- Resident -- Anomaly : receives_alert (0..*, 0..*)
- Resident -- ControlDecision : makes_decision (0..*, 0..*)
- Resident -- EnergyFlow : consumes_energy (0..*, 0..*)
- Resident -- TariffAPIConnection : uses_connection (1, 1)
- Resident -- WeatherForecastServiceConnection : uses_connection (1, 1)
- HomeBattery -- ControlDecision : controlled_by (0..*, 0..*)
- HomeBattery -- EnergyFlow : involved_in (0..*, 0..*)
- SmartAppliance -- ControlDecision : controlled_by (0..*, 0..*)
- SmartAppliance -- EnergyFlow : involved_in (0..*, 0..*)
- PowerSource -- ControlDecision : related_to (0..*, 0..*)
- PowerSink -- ControlDecision : related_to (0..*, 0..*)

UML Domain Model (PlantUML):
@startuml
class Resident
class Appliance
class Schedule
class OptimizedSchedule
class TariffSignal
class SolarGenerationForecast
class EnergyData
class Anomaly
class ControlDecision
class EnergyFlow
class ResidentPreferences
class TariffAPIConnection
class WeatherForecastServiceConnection
class HomeBattery
class PowerSource
class PowerSink

Resident -- Schedule : has_schedule
Resident -- OptimizedSchedule : has_optimized_schedule
Resident -- Anomaly : receives_alert
Resident -- ControlDecision : makes_decision
Resident -- EnergyFlow : consumes_energy
Resident -- TariffAPIConnection : uses_connection
Resident -- WeatherForecastServiceConnection : uses_connection
HomeBattery -- ControlDecision : controlled_by
HomeBattery -- EnergyFlow : involved_in
SmartAppliance -- ControlDecision : controlled_by
SmartAppliance -- EnergyFlow : involved_in
PowerSource -- ControlDecision : related_to
PowerSink -- ControlDecision : related_to

@enduml