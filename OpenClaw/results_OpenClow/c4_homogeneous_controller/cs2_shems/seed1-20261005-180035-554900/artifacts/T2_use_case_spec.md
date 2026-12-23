Here is the complete corrected artifact:

**UC1: View Energy Status**

1. Use Case ID: UC1
2. Use Case Name: View Energy Status
3. Actors involved: Resident
4. Preconditions: The system is initialized, and the resident has a valid account.
5. Postconditions: The resident has viewed the real-time energy status, including generation, consumption, and battery state of charge.
6. Main Flow:
    1. The resident logs in to the mobile app.
    2. The system displays the real-time energy status, including generation, consumption, and battery state of charge.
    3. The resident views the energy status.

7. Alternative Flows:
    None

8. System Operations:
    viewEnergyStatus(): void

**UC2: Set Preferences**

1. Use Case ID: UC2
2. Use Case Name: Set Preferences
3. Actors involved: Resident
4. Preconditions: The system is initialized, and the resident has a valid account.
5. Postconditions: The resident's preferences are updated, including comfort and cost preferences.
6. Main Flow:
    1. The resident logs in to the mobile app.
    2. The system displays the current preferences.
    3. The resident sets new comfort and cost preferences.
    4. The system updates the resident's preferences.

7. Alternative Flows:
    None

8. System Operations:
    setComfortPreferences(comfortTemperatureRange: TemperatureRange, targetTemperature: Temperature): void
    setCostPreferences(maximumElectricitySpendPerDay: Currency, preferredEVChargeBeforeTime: Time): void

**UC3: Optimize Appliance Scheduling**

1. Use Case ID: UC3
2. Use Case Name: Optimize Appliance Scheduling
3. Actors involved: SHEMS
4. Preconditions: The system is initialized, and the resident has set preferences.
5. Postconditions: The system has optimized appliance scheduling based on resident preferences and real-time tariff signals.
6. Main Flow:
    1. The system receives real-time tariff signals from the utility.
    2. The system optimizes appliance scheduling based on resident preferences and real-time tariff signals.
    3. The system schedules appliances.

7. Alternative Flows:
    None

8. System Operations:
    optimizeApplianceScheduling(realTimeTariffSignals: TariffSignals): void

**UC4: Detect Anomalies**

1. Use Case ID: UC4
2. Use Case Name: Detect Anomalies
3. Actors involved: SHEMS
4. Preconditions: The system is initialized, and the resident has set preferences.
5. Postconditions: The system has detected anomalies and alerted the resident.
6. Main Flow:
    1. The system monitors energy consumption and detects an anomaly.
    2. The system alerts the resident.

7. Alternative Flows:
    None

8. System Operations:
    detectAnomaly(): void

**UC5: Maintain Audit Log**

1. Use Case ID: UC5
2. Use Case Name: Maintain Audit Log
3. Actors involved: SHEMS
4. Preconditions: The system is initialized.
5. Postconditions: The system has maintained an audit log of all control decisions and energy flows.
6. Main Flow:
    1. The system makes a control decision.
    2. The system logs the decision and energy flow.

7. Alternative Flows:
    None

8. System Operations:
    maintainAuditLog(controlDecision: ControlDecision, energyFlow: EnergyFlow): void

**UC6: Produce Daily Summaries**

1. Use Case ID: UC6
2. Use Case Name: Produce Daily Summaries
3. Actors involved: SHEMS
4. Preconditions: The system is initialized.
5. Postconditions: The system has produced daily summaries of energy self-sufficiency ratio, cost saved vs. naive schedule, and carbon avoided.
6. Main Flow:
    1. The system calculates daily summaries.
    2. The system produces daily summaries.

7. Alternative Flows:
    None

8. System Operations:
    produceDailySummaries(): void

**UC7: Override Automatic Schedule**

1. Use Case ID: UC7
2. Use Case Name: Override Automatic Schedule
3. Actors involved: Resident
4. Preconditions: The system is initialized, and the resident has set preferences.
5. Postconditions: The resident has overridden an automatic schedule, and the override is logged.
6. Main Flow:
    1. The resident logs in to the mobile app.
    2. The system displays the automatic schedule.
    3. The resident overrides the automatic schedule.
    4. The system logs the override.

7. Alternative Flows:
    None

8. System Operations:
    overrideAutomaticSchedule(): void

**UC8: Integrate with Third-Party APIs**

1. Use Case ID: UC8
2. Use Case Name: Integrate with Third-Party APIs
3. Actors involved: SHEMS
4. Preconditions: The system is initialized.
5. Postconditions: The system has integrated with third-party APIs using scoped tokens with explicit consent.
6. Main Flow:
    1. The system requests consent from the resident.
    2. The resident grants consent.
    3. The system integrates with third-party APIs using scoped tokens.

7. Alternative Flows:
    None

8. System Operations:
    integrateWithThirdPartyAPIs(consent: Consent): void