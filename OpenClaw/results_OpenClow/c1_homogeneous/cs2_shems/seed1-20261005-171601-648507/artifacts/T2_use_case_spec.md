**UC1: View Energy Status**

* Use Case ID: UC1
* Use Case Name: View Energy Status
* Actors involved: Resident
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The resident's mobile app displays the current energy status (generation, consumption, and battery state of charge).
* Main Flow:
    1. The resident opens the mobile app.
    2. The system retrieves the resident's energy status data.
    3. The system displays the energy status data on the mobile app.
* Alternative Flows:
    None
* System Operations:
    - viewEnergyStatus(): void

**UC2: Set Preferences**

* Use Case ID: UC2
* Use Case Name: Set Preferences
* Actors involved: Resident
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system updates the resident's preferences (comfort and cost).
* Main Flow:
    1. The resident opens the mobile app.
    2. The resident navigates to the preferences menu.
    3. The resident sets their comfort and cost preferences.
    4. The system updates the resident's preferences.
* Alternative Flows:
    None
* System Operations:
    - setComfortPreference(comfortLevel: int, costPreference: int): void

**UC3: Optimize Appliance Scheduling**

* Use Case ID: UC3
* Use Case Name: Optimize Appliance Scheduling
* Actors involved: Resident, Utility
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system optimizes appliance scheduling based on resident preferences and real-time tariff signals from the utility.
* Main Flow:
    1. The system retrieves the resident's preferences.
    2. The system retrieves the real-time tariff signals from the utility.
    3. The system optimizes appliance scheduling.
    4. The system schedules appliances according to the optimized schedule.
* Alternative Flows:
    None
* System Operations:
    - optimizeApplianceScheduling(): void

**UC4: Detect Anomalies**

* Use Case ID: UC4
* Use Case Name: Detect Anomalies
* Actors involved: Resident, Utility
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system detects anomalies and alerts the resident.
* Main Flow:
    1. The system monitors energy consumption and generation.
    2. The system detects an anomaly.
    3. The system alerts the resident.
* Alternative Flows:
    None
* System Operations:
    - detectAnomaly(): void

**UC5: Maintain Audit Log**

* Use Case ID: UC5
* Use Case Name: Maintain Audit Log
* Actors involved: Resident
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system maintains an audit log of all control decisions and energy flows.
* Main Flow:
    1. The system makes a control decision.
    2. The system logs the decision in the audit log.
    3. The system updates the energy flow data.
* Alternative Flows:
    None
* System Operations:
    - logControlDecision(decision: string): void

**UC6: Produce Daily Summaries**

* Use Case ID: UC6
* Use Case Name: Produce Daily Summaries
* Actors involved: Resident
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system produces daily summaries of energy self-sufficiency ratio, cost saved vs. naive schedule, and carbon avoided.
* Main Flow:
    1. The system calculates the daily energy self-sufficiency ratio.
    2. The system calculates the daily cost saved vs. naive schedule.
    3. The system calculates the daily carbon avoided.
    4. The system produces the daily summaries.
* Alternative Flows:
    None
* System Operations:
    - produceDailySummaries(): void

**UC7: Override Automatic Schedule**

* Use Case ID: UC7
* Use Case Name: Override Automatic Schedule
* Actors involved: Resident
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system overrides the automatic schedule, and the resident's override is logged.
* Main Flow:
    1. The resident requests to override the automatic schedule.
    2. The system logs the override request.
    3. The system updates the automatic schedule.
* Alternative Flows:
    None
* System Operations:
    - overrideAutomaticSchedule(): void

**UC8: Integrate with Third-Party APIs**

* Use Case ID: UC8
* Use Case Name: Integrate with Third-Party APIs
* Actors involved: Resident, Weather Forecast API, Utility Tariff API
* Preconditions: The system is initialized, and the resident has a valid account.
* Postconditions: The system integrates with third-party APIs using scoped tokens with explicit consent.
* Main Flow:
    1. The system requests consent from the resident to integrate with third-party APIs.
    2. The resident grants consent.
    3. The system integrates with the third-party APIs.
* Alternative Flows:
    None
* System Operations:
    - integrateWithThirdPartyAPIs(): void