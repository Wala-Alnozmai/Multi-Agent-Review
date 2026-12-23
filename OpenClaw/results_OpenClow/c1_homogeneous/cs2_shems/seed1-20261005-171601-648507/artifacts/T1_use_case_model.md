**Functional Requirements:**

FR1: The system coordinates energy production, storage, and consumption across a connected household.
FR2: Residents can view real-time generation, consumption, and battery state of charge through a mobile app.
FR3: Residents can set comfort and cost preferences (e.g., target temperature range, maximum electricity spend per day, preferred EV charge-before time).
FR4: The system optimizes appliance scheduling based on resident preferences and real-time tariff signals from the utility.
FR5: The system respects hard constraints such as battery state-of-charge limits, appliance physical constraints, and grid export limits.
FR6: The system detects anomalies (unexpected consumption spikes, inverter faults, battery degradation) and alerts residents.
FR7: The system maintains an audit log of all control decisions and energy flows for transparency and debugging.
FR8: The system produces daily summaries (energy self-sufficiency ratio, cost saved vs. naive schedule, carbon avoided).
FR9: Residents can override an automatic schedule at any time; overrides are logged and expire after the current optimization window unless pinned.
FR10: The system integrates with third-party APIs (utility tariff, weather forecast) using scoped tokens with explicit consent.

**Non-Functional Requirements:**

NFR1: The system must operate safely and autonomously.
NFR2: The system must respect resident preferences and comfort levels.
NFR3: The system must minimize energy costs and carbon footprint.
NFR4: The system must maintain data integrity and accuracy.
NFR5: The system must ensure data confidentiality and security.

**Actors:**

* Resident: The person who uses the mobile app to interact with the system.
* Utility: The external entity that provides real-time tariff signals and energy grid connection.
* Weather Forecast API: The external entity that provides weather forecast data.
* Utility Tariff API: The external entity that provides real-time energy tariff data.

**Use Cases:**

* UC1: View Energy Status (Residents can view real-time generation, consumption, and battery state of charge through a mobile app.)
* UC2: Set Preferences (Residents can set comfort and cost preferences through a mobile app.)
* UC3: Optimize Appliance Scheduling (The system optimizes appliance scheduling based on resident preferences and real-time tariff signals from the utility.)
* UC4: Detect Anomalies (The system detects anomalies and alerts residents.)
* UC5: Maintain Audit Log (The system maintains an audit log of all control decisions and energy flows.)
* UC6: Produce Daily Summaries (The system produces daily summaries of energy self-sufficiency ratio, cost saved vs. naive schedule, and carbon avoided.)
* UC7: Override Automatic Schedule (Residents can override an automatic schedule at any time; overrides are logged and expire after the current optimization window unless pinned.)
* UC8: Integrate with Third-Party APIs (The system integrates with third-party APIs using scoped tokens with explicit consent.)

**UML Use Case Diagram (PlantUML):**

```plantuml
@startuml
left to right direction
actor Resident
rectangle SHEMS {
  (View Energy Status)
  (Set Preferences)
  (Optimize Appliance Scheduling)
  (Detect Anomalies)
  (Maintain Audit Log)
  (Produce Daily Summaries)
  (Override Automatic Schedule)
  (Integrate with Third-Party APIs)
}
Resident --> (View Energy Status)
Resident --> (Set Preferences)
Resident --> (Optimize Appliance Scheduling)
Resident --> (Detect Anomalies)
Resident --> (Maintain Audit Log)
Resident --> (Produce Daily Summaries)
Resident --> (Override Automatic Schedule)
Resident --> (Integrate with Third-Party APIs)
@enduml
```