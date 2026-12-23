**Part 1 — Requirements Analysis**

Functional Requirements (FR):
FR1: The system continuously forecasts near-term solar generation and household demand.
FR2: The system optimizes appliance scheduling based on resident preferences and real-time tariff signals.
FR3: The system allows residents to override automatic schedules at any time.
FR4: The system respects hard constraints such as battery state-of-charge limits, appliance physical constraints, and grid export limits.
FR5: The system detects anomalies and alerts residents.
FR6: The system maintains an audit log of all control decisions and energy flows.
FR7: The system produces daily summaries of energy self-sufficiency, cost saved, and carbon avoided.

Non-Functional Requirements (NFR):
NFR1: The system operates safely and autonomously without human intervention.
NFR2: The system ensures data security and privacy by requiring authenticated resident credentials for device control.
NFR3: The system uses scoped tokens with explicit consent for third-party integrations.
NFR4: The system provides a user-friendly mobile app for real-time monitoring and control.
NFR5: The system ensures high availability and reliability.
NFR6: The system is scalable to accommodate additional smart appliances and energy sources.
NFR7: The system is easy to install, configure, and maintain.

**Part 2 — Use Case Modeling**

Actors:
- Resident
- Utility (for tariff signals)
- Weather Forecast Service
- Smart Appliances (HVAC, water heater, EV charger, dishwasher, washer/dryer)
- Home Battery
- Rooftop Solar Panels
- Grid

Use Cases:
UC1: Resident Registration (Allows residents to create and manage their accounts)
UC2: Preference Setting (Enables residents to set comfort and cost preferences)
UC3: Real-Time Monitoring (Provides residents with real-time generation, consumption, and battery state of charge data)
UC4: Schedule Override (Allows residents to override automatic schedules)
UC5: Anomaly Detection and Alerting (Detects anomalies and notifies residents)
UC6: Audit Logging (Maintains an audit log of all control decisions and energy flows)
UC7: Daily Summary Generation (Produces daily summaries of energy self-sufficiency, cost saved, and carbon avoided)
UC8: Appliance Scheduling Optimization (Optimizes appliance scheduling based on resident preferences and real-time tariff signals)
UC9: Battery Management (Manages the home battery's charge and discharge cycles)
UC10: Grid Interaction Management (Handles grid connection, export limits, and import requirements)

UML Use Case Diagram (PlantUML):

```plantuml
@startuml
!define PLANT_UML_COLOR_WHITE  #FFFFFF
!define PLANT_UML_COLOR_GRAY #CCCCCC
!define PLANT_UML_COLOR_BLACK #000000
!define PLANT_UML_COLOR_BLUE #0000CC
!define PLANT_UML_COLOR_GREEN #008000
!define PLANT_UML_COLOR_RED #CC0000

skinparam background #FFFFFF
skinparam handNotation Natural

actor Resident as User
actor Utility as TariffProvider
actor WeatherForecastService as ForecastService
actor SmartAppliances as Appliances
actor HomeBattery as Battery
actor SolarPanels as Panels
actor Grid as GridProvider

rectangle System as SHEMS {
    <<include>> UC1 Resident Registration
    <<include>> UC2 Preference Setting
    <<include>> UC3 Real-Time Monitoring
    <<include>> UC4 Schedule Override
    <<include>> UC5 Anomaly Detection and Alerting
    <<include>> UC6 Audit Logging
    <<include>> UC7 Daily Summary Generation
    <<include>> UC8 Appliance Scheduling Optimization
    <<include>> UC9 Battery Management
    <<include>> UC10 Grid Interaction Management
}

User --> SHEMS : UC1
User --> SHEMS : UC2
User --> SHEMS : UC3
User --> SHEMS : UC4
User --> SHEMS : UC5
User --> SHEMS : UC6
User --> SHEMS : UC7
User --> SHEMS : UC8
User --> SHEMS : UC9
User --> SHEMS : UC10

Utility <|| Tariff Signals : UC8
ForecastService <|| Weather Forecasts : UC8
SmartAppliances <|| Appliance Data : UC8, UC9
HomeBattery <|| Battery Status : UC9
SolarPanels <|| Solar Generation : UC1, UC3, UC8
GridProvider <|| Grid Data : UC10

@enduml
```

This structured document covers both requirements analysis and use case modeling for the Smart Home Energy Management System (SHEMS) as described. It includes unique identifiers for functional and non-functional requirements, a list of actors, use cases with IDs, and a UML use-case diagram in PlantUML notation.