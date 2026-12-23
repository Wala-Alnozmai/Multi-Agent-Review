**Part 1 — Requirements Analysis**

Functional Requirements (FR):
FR1: The system continuously forecasts near-term solar generation and household demand.
FR2: The system optimizes appliance scheduling based on resident preferences and real-time tariff signals.
FR3: The system allows residents to override automatic schedules at any time.
FR4: The system respects hard constraints such as battery state-of-charge limits, appliance physical constraints, and grid export limits.
FR5: The system detects anomalies (unexpected consumption spikes, inverter faults, battery degradation) and alerts residents.
FR6: The system maintains an audit log of all control decisions and energy flows.
FR7: The system produces daily summaries (energy self-sufficiency ratio, cost saved vs. naive schedule, carbon avoided).

Non-Functional Requirements (NFR):
NFR1: The system operates safely and autonomously without human intervention.
NFR2: The system ensures secure device control requiring authenticated resident credentials.
NFR3: The system provides third-party integrations with scoped tokens and explicit consent.
NFR4: The system ensures privacy by not exposing sensitive data to unauthorized entities.
NFR5: The system provides a user-friendly mobile app for real-time monitoring and control.
NFR6: The system ensures high availability and reliability.
NFR7: The system is scalable to accommodate additional smart appliances and energy sources.

**Part 2 — Use Case Modeling**

Actors:
- Resident
- Utility (for tariff signals)
- Weather Forecast Service
- Home Battery
- Solar Inverter
- Smart Appliances (HVAC, water heater, EV charger, dishwasher, washer/dryer)

Use Cases:
UC1: Monitor Energy Production and Consumption (Resident views real-time generation, consumption, and battery state of charge through the mobile app)
UC2: Set Comfort and Cost Preferences (Resident sets target temperature range, maximum electricity spend per day, and preferred EV charge-before time via the mobile app)
UC3: Override Automatic Schedule (Resident overrides an automatic schedule at any time; overrides are logged and expire after the current optimization window unless pinned)
UC4: Optimize Appliance Scheduling (System optimizes appliance scheduling based on resident preferences and real-time tariff signals)
UC5: Detect and Alert Anomalies (System detects anomalies and alerts residents)
UC6: Maintain Audit Log (System maintains an audit log of all control decisions and energy flows)
UC7: Generate Daily Summaries (System produces daily summaries of energy self-sufficiency ratio, cost saved vs. naive schedule, and carbon avoided)
UC8: Integrate with Utility Tariff API (System integrates with the utility tariff API for real-time tariff signals)
UC9: Integrate with Weather Forecast Service (System integrates with the weather forecast service for near-term solar generation forecasts)
UC10: Control Home Battery (System controls the home battery for charging from solar surplus or cheap grid power and discharging during high-tariff peaks)
UC11: Control Smart Appliances (System controls smart appliances, deferring loads to low-tariff or high-generation windows)

UML Use Case Diagram (PlantUML):

```plantuml
@startuml
!define PLANT_UML_COLOR_WHITE  #FFFFFF
!define PLANT_UML_COLOR_GRAY #CCCCCC
!define PLANT_UML_COLOR_BLACK #000000
!define PLANT_UML_COLOR_BLUE #0000CC
!define PLANT_UML_COLOR_GREEN #008000
!define PLANT_UML_COLOR_RED #CC0000

skinparam backgroundColor white
skinparam monochrome false

actor Resident as User
actor Utility as Utility
actor WeatherForecastService as Weather
rectangle System as SHEMS {
    UC1: Monitor Energy Production and Consumption
    UC2: Set Comfort and Cost Preferences
    UC3: Override Automatic Schedule
    UC4: Optimize Appliance Scheduling
    UC5: Detect and Alert Anomalies
    UC6: Maintain Audit Log
    UC7: Generate Daily Summaries
    UC8: Integrate with Utility Tariff API
    UC9: Integrate with Weather Forecast Service
    UC10: Control Home Battery
    UC11: Control Smart Appliances
}

User --> SHEMS : UC1, UC2, UC3
Utility --> SHEMS : UC8
Weather --> SHEMS : UC9
SHEMS --> HomeBattery : UC10
SHEMS --> SmartAppliances : UC11
@enduml
```

This document provides a comprehensive requirements analysis and use case modeling for the Smart Home Energy Management System (SHEMS). It includes functional and non-functional requirements, identified actors, use cases with unique IDs, and a UML use-case diagram in PlantUML notation.