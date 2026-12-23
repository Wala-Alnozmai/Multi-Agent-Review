## Use Case Specifications

### UC1: Resident Registration

1. **Actors:** Resident
2. **Preconditions:** None
3. **Postconditions:** A new resident account is created with a unique identifier.
4. **Main Flow:**
    1. Resident initiates registration by providing necessary details (name, email, password).
    2. System validates the input data.
    3. Upon successful validation, the system creates a new resident account and sends a confirmation email.
5. **Alternative Flows:**
   - 1a: If input data validation fails, the system displays error messages and prompts the resident to correct the input.
6. **System Operations:**
   - `registerResident(name: String, email: String, password: String): ResidentId`

### UC2: Preference Setting

1. **Actors:** Resident
2. **Preconditions:** Resident is logged in.
3. **Postconditions:** Resident's comfort and cost preferences are updated.
4. **Main Flow:**
    1. Resident navigates to the preference setting page.
    2. Resident inputs or modifies comfort and cost preferences.
    3. System saves the updated preferences.
5. **Alternative Flows:**
   - None
6. **System Operations:**
   - `updatePreferences(residentId: ResidentId, comfortPreferences: ComfortSettings, costPreferences: CostSettings): Void`

### UC3: Real-Time Monitoring

1. **Actors:** Resident
2. **Preconditions:** Resident is logged in.
3. **Postconditions:** Resident views real-time generation, consumption, and battery state of charge data.
4. **Main Flow:**
    1. Resident navigates to the real-time monitoring page.
    2. System fetches and displays real-time data from connected devices and services.
5. **Alternative Flows:**
   - None
6. **System Operations:**
   - `fetchRealTimeData(): RealTimeData`

### UC4: Schedule Override

1. **Actors:** Resident
2. **Preconditions:** Resident is logged in.
3. **Postconditions:** The resident's selected appliance schedule is overridden.
4. **Main Flow:**
    1. Resident navigates to the schedule override page.
    2. Resident selects an appliance and sets a new schedule.
    3. System updates the appliance schedule.
5. **Alternative Flows:**
   - 2a: If the resident attempts to override a schedule during a locked period, the system displays an error message.
6. **System Operations:**
   - `overrideSchedule(residentId: ResidentId, applianceId: ApplianceId, newSchedule: Schedule): Void`

### UC5: Anomaly Detection and Alerting

1. **Actors:** System
2. **Preconditions:** System is monitoring energy flows and appliance behavior.
3. **Postconditions:** Resident is notified of detected anomalies.
4. **Main Flow:**
    1. System continuously monitors energy flows and appliance behavior.
    2. Upon detecting an anomaly, the system identifies the root cause.
    3. The system sends an alert to the resident.
5. **Alternative Flows:**
   - 2a: If no anomaly is detected, the system continues monitoring.
6. **System Operations:**
   - `detectAnomaly(): Anomaly`

### UC6: Audit Logging

1. **Actors:** System
2. **Preconditions:** System operation triggering an audit log entry.
3. **Postconditions:** An entry is added to the audit log.
4. **Main Flow:**
    1. System operation (e.g., schedule override, preference update) is initiated.
    2. System records the operation details, including timestamp, resident ID, and affected appliance/preference.
5. **Alternative Flows:**
   - None
6. **System Operations:**
   - `logAuditEntry(operationType: OperationType, residentId: ResidentId, affectedElements: AffectedElements): Void`

### UC7: Daily Summary Generation

1. **Actors:** System
2. **Preconditions:** End of the day.
3. **Postconditions:** Daily summary report is generated and made available to the resident.
4. **Main Flow:**
    1. System collects energy generation, consumption, and battery data for the day.
    2. The system calculates energy self-sufficiency, cost saved, and carbon avoided.
    3. System generates a daily summary report.
5. **Alternative Flows:**
   - None
6. **System Operations:**
   - `generateDailySummary(): DailySummaryReport`

### UC8: Appliance Scheduling Optimization

1. **Actors:** System, Utility (for tariff signals), WeatherForecastService (for forecasts), SmartAppliances
2. **Preconditions:** Real-time tariff signals and weather forecasts are available.
3. **Postconditions:** Optimal appliance schedules are generated and applied.
4. **Main Flow:**
    1. System fetches real-time tariff signals and weather forecasts.
    2. The system optimizes appliance schedules based on resident preferences, tariff signals, and forecasts.
    3. System applies the optimized schedules to the smart appliances.
5. **Alternative Flows:**
   - 3a: If optimization fails due to hard constraints, the system applies a safe, constraint-compliant schedule.
6. **System Operations:**
   - `optimizeApplianceScheduling(tariffSignals: TariffSignals, weatherForecasts: WeatherForecasts, residentPreferences: Preferences): Schedule`

### UC9: Battery Management

1. **Actors:** System, HomeBattery
2. **Preconditions:** Home battery is connected and operational.
3. **Postconditions:** Battery charge and discharge cycles are managed according to system optimization.
4. **Main Flow:**
    1. System determines the optimal battery charge/discharge strategy based on generation, consumption, and storage capacity.
    2. System sends commands to the home battery to execute the strategy.
5. **Alternative Flows:**
   - 2a: If battery state-of-charge limits are reached, the system adjusts the strategy to prevent overcharging or overdischarging.
6. **System Operations:**
   - `manageBattery(batteryStatus: BatteryStatus, optimizationStrategy: OptimizationStrategy): Void`

### UC10: Grid Interaction Management

1. **Actors:** System, Grid
2. **Preconditions:** System is connected to the grid.
3. **Postconditions:** Grid interaction is managed according to system optimization and hard constraints.
4. **Main Flow:**
    1. System determines the optimal grid interaction strategy based on generation, consumption, and export/import limits.
    2. System sends commands to the grid for export or import as needed.
5. **Alternative Flows:**
   - 2a: If grid interaction limits are reached, the system adjusts the strategy to prevent exceeding limits.
6. **System Operations:**
   - `manageGridInteraction(gridData: GridData, optimizationStrategy: OptimizationStrategy): Void`