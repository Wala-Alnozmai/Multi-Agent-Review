### Part 1 — UML Sequence Diagrams

#### 1. Register Resident

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: register(password: String): Resident

@enduml
```

#### 2. Add Appliance

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: addAppliance(appliance: Appliance): boolean

package Appliance
Appliance(appliance)

@enduml
```

#### 3. Schedule Appliance

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: scheduleAppliance(appliance: Appliance, schedule: Schedule): boolean

package Appliance
Appliance(appliance)
package Schedule
Schedule(schedule)

@enduml
```

#### 4. Unschedule Appliance

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: unscheduleAppliance(appliance: Appliance): boolean

package Appliance
Appliance(appliance)
package Schedule
Schedule(schedule)

@enduml
```

#### 5. Get Resident Schedules

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getSchedules(): List<Schedule>

@enduml
```

#### 6. Get Optimized Schedule

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getOptimizedSchedule(): OptimizedSchedule

@enduml
```

#### 7. Update Resident Preferences

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: updatePreferences(preferences: ResidentPreferences): boolean

package ResidentPreferences
ResidentPreferences(preferences)

@enduml
```

#### 8. Get Resident Preferences

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getPreferences(): ResidentPreferences

@enduml
```

#### 9. Get Tariff Signals

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getTariffSignals(): List<TariffSignal>

@enduml
```

#### 10. Get Solar Generation Forecast

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getSolarGenerationForecast(): List<SolarGenerationForecast>

@enduml
```

#### 11. Get Energy Data

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getEnergyData(): List<EnergyData>

@enduml
```

#### 12. Get Anomalies

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getAnomalies(): List<Anomaly>

@enduml
```

#### 13. Get Control Decisions

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getControlDecisions(): List<ControlDecision>

@enduml
```

#### 14. Get Energy Flows

```plantuml
@startuml
hide empty package

package Resident
Resident(resident)
Resident->resident: getEnergyFlows(): List<EnergyFlow>

@enduml
```

### Part 2 — Design Class Diagram

```plantuml
@startuml
hide empty package

class Resident {
  - residentId: String
  - password: String

  + Resident(residentId: String, password: String)
  + register(password: String): Resident
  + addAppliance(appliance: Appliance): boolean
  + scheduleAppliance(appliance: Appliance, schedule: Schedule): boolean
  + unscheduleAppliance(appliance: Appliance): boolean
  + getSchedules(): List<Schedule>
  + getOptimizedSchedule(): OptimizedSchedule
  + updatePreferences(preferences: ResidentPreferences): boolean
  + getPreferences(): ResidentPreferences
  + getTariffSignals(): List<TariffSignal>
  + getSolarGenerationForecast(): List<SolarGenerationForecast>
  + getEnergyData(): List<EnergyData>
  + getAnomalies(): List<Anomaly>
  + getControlDecisions(): List<ControlDecision>
  + getEnergyFlows(): List<EnergyFlow>
}

class Appliance {
  - applianceId: String
  - name: String
}

class Schedule {
  - scheduleId: String
  - startTime: DateTime
  - endTime: DateTime
}

class OptimizedSchedule {
  - optimizedScheduleId: String
  - applianceId: String
  - startTime: DateTime
  - endTime: DateTime
}

class TariffSignal {
  - tariffSignalId: String
  - time: DateTime
  - price: BigDecimal
}

class SolarGenerationForecast {
  - forecastId: String
  - time: DateTime
  - generation: BigDecimal
}

class EnergyData {
  - energyDataId: String
  - consumption: BigDecimal
  - generation: BigDecimal
  - timestamp: DateTime
}

class Anomaly {
  - anomalyId: String
  - type: String
  - severity: String
  - timestamp: DateTime
}

class ControlDecision {
  - decisionId: String
  - applianceId: String
  - command: String
  - timestamp: DateTime
}

class EnergyFlow {
  - energyFlowId: String
  - applianceId: String
  - energy: BigDecimal
  - direction: String
  - timestamp: DateTime
}

class ResidentPreferences {
  - residentId: String
  - targetTempRange: String
  - maxDailySpend: BigDecimal
  - evChargeBefore: boolean
}

class TariffAPIConnection {
  - connectionId: String
  - utilityId: String
  - url: String
}

class WeatherForecastServiceConnection {
  - connectionId: String
  - weatherServiceId: String
  - url: String
}

class HomeBattery {
  - batteryId: String
  - capacity: BigDecimal
  - stateOfCharge: BigDecimal
}

class PowerSource {
  - powerSourceId: String
  - name: String
}

class PowerSink {
  - powerSinkId: String
  - name: String
}

Resident --* Schedule : has_schedule
Resident --* OptimizedSchedule : has_optimized_schedule
Resident --* Anomaly : receives_alert
Resident --* ControlDecision : makes_decision
Resident --* EnergyFlow : consumes_energy
Resident --1 TariffAPIConnection : uses_connection
Resident --1 WeatherForecastServiceConnection : uses_connection
HomeBattery --* ControlDecision : controlled_by
HomeBattery --* EnergyFlow : involved_in
SmartAppliance --* ControlDecision : controlled_by
SmartAppliance --* EnergyFlow : involved_in
PowerSource --* ControlDecision : related_to
PowerSink --* ControlDecision : related_to

@enduml
```