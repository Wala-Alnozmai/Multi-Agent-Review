## Use Case Specifications

### UC1: Monitor Energy Production and Consumption

1. **Actors**: Resident
2. **Preconditions**:
   - The system is operational.
   - The resident is authenticated.
3. **Postconditions**:
   - The resident views real-time generation, consumption, and battery state of charge through the mobile app.
4. **Main Flow**:
   1. The resident opens the mobile app.
   2. The system retrieves real-time generation, consumption, and battery state of charge data.
   3. The system displays the data on the app's dashboard.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `displayRealTimeEnergyData(residentId: String): Void`

### UC2: Set Comfort and Cost Preferences

1. **Actors**: Resident
2. **Preconditions**:
   - The system is operational.
   - The resident is authenticated.
3. **Postconditions**:
   - The resident's target temperature range, maximum electricity spend per day, and preferred EV charge-before time are stored in the system.
4. **Main Flow**:
   1. The resident opens the mobile app.
   2. The resident navigates to the preferences section.
   3. The resident inputs or modifies the target temperature range, maximum electricity spend per day, and preferred EV charge-before time.
   4. The system stores the updated preferences.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `updateResidentPreferences(residentId: String, targetTempRange: TemperatureRange, maxDailySpend: Float, evChargeBefore: Time): Void`

### UC3: Override Automatic Schedule

1. **Actors**: Resident
2. **Preconditions**:
   - The system is operational.
   - The resident is authenticated.
   - An automatic schedule exists.
3. **Postconditions**:
   - The resident's override is logged, and the schedule is temporarily modified.
4. **Main Flow**:
   1. The resident opens the mobile app.
   2. The resident navigates to the schedule override section.
   3. The resident selects an appliance or time slot to override.
   4. The system logs the override and modifies the schedule accordingly.
5. **Alternative Flows**:
   - 3a: If the resident attempts to override a pinned schedule, the system informs the resident that the override will persist until manually removed.
6. **System Operations**:
   - `overrideAutomaticSchedule(residentId: String, applianceId: String, startTime: Time, endTime: Time): Void`
   - `pinOverride(residentId: String, overrideId: String): Void`
   - `removePinnedOverride(residentId: String, overrideId: String): Void`

### UC4: Optimize Appliance Scheduling

1. **Actors**: System
2. **Preconditions**:
   - The system is operational.
   - Real-time tariff signals and resident preferences are available.
3. **Postconditions**:
   - The system has generated an optimized schedule for smart appliances.
4. **Main Flow**:
   1. The system retrieves real-time tariff signals from the Utility.
   2. The system retrieves resident preferences from the Resident.
   3. The system calculates the optimal schedule for smart appliances based on tariff signals and preferences.
   4. The system applies the optimized schedule to the smart appliances.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `optimizeApplianceSchedule(tariffSignals: TariffSignals, residentPreferences: ResidentPreferences): OptimizedSchedule`

### UC5: Detect and Alert Anomalies

1. **Actors**: System
2. **Preconditions**:
   - The system is operational.
   - Energy consumption and generation data are available.
3. **Postconditions**:
   - The system has detected anomalies, and residents have been alerted.
4. **Main Flow**:
   1. The system continuously monitors energy consumption and generation data.
   2. The system identifies unexpected consumption spikes, inverter faults, or battery degradation.
   3. The system generates an alert for each detected anomaly.
   4. The system notifies the resident(s) via the mobile app.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `detectAnomalies(energyData: EnergyData): List<Anomaly>`
   - `notifyResident(residentId: String, anomaly: Anomaly): Void`

### UC6: Maintain Audit Log

1. **Actors**: System
2. **Preconditions**:
   - The system is operational.
3. **Postconditions**:
   - The system maintains an audit log of all control decisions and energy flows.
4. **Main Flow**:
   1. The system records each control decision and energy flow event.
   2. The system stores the event details in the audit log.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `logControlDecision(decision: ControlDecision, energyFlow: EnergyFlow): Void`

### UC7: Generate Daily Summaries

1. **Actors**: System
2. **Preconditions**:
   - The system is operational.
   - Daily energy data is available.
3. **Postconditions**:
   - The system has produced daily summaries for the resident.
4. **Main Flow**:
   1. The system retrieves daily energy data.
   2. The system calculates energy self-sufficiency ratio, cost saved vs. naive schedule, and carbon avoided.
   3. The system generates a daily summary report.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `generateDailySummary(dailyEnergyData: DailyEnergyData): DailySummaryReport`

### UC8: Integrate with Utility Tariff API

1. **Actors**: System, Utility
2. **Preconditions**:
   - The system is operational.
   - The Utility's tariff API is accessible.
3. **Postconditions**:
   - The system has integrated with the Utility's tariff API and can retrieve real-time tariff signals.
4. **Main Flow**:
   1. The system establishes a connection with the Utility's tariff API.
   2. The system periodically retrieves real-time tariff signals.
   3. The system stores the tariff signals for use in optimization.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `connectToTariffAPI(utilityId: String): TariffAPIConnection`
   - `retrieveTariffSignals(connection: TariffAPIConnection): TariffSignals`

### UC9: Integrate with Weather Forecast Service

1. **Actors**: System, Weather Forecast Service
2. **Preconditions**:
   - The system is operational.
   - The Weather Forecast Service is accessible.
3. **Postconditions**:
   - The system has integrated with the Weather Forecast Service and can retrieve near-term solar generation forecasts.
4. **Main Flow**:
   1. The system establishes a connection with the Weather Forecast Service.
   2. The system periodically retrieves near-term solar generation forecasts.
   3. The system stores the forecasts for use in optimization.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `connectToWeatherForecastService(weatherServiceId: String): WeatherForecastServiceConnection`
   - `retrieveSolarGenerationForecast(connection: WeatherForecastServiceConnection): SolarGenerationForecast`

### UC10: Control Home Battery

1. **Actors**: System, Home Battery
2. **Preconditions**:
   - The system is operational.
   - The Home Battery is connected and functional.
3. **Postconditions**:
   - The system has controlled the Home Battery for charging and discharging.
4. **Main Flow**:
   1. The system determines the optimal charging and discharging strategy based on solar generation, load, and tariff signals.
   2. The system sends commands to the Home Battery to charge from solar surplus or cheap grid power and discharge during high-tariff peaks.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `controlBatteryCharging(battery: HomeBattery, powerSource: PowerSource): Void`
   - `controlBatteryDischarging(battery: HomeBattery, powerSink: PowerSink): Void`

### UC11: Control Smart Appliances

1. **Actors**: System, Smart Appliances
2. **Preconditions**:
   - The system is operational.
   - Smart Appliances are connected and functional.
3. **Postconditions**:
   - The system has controlled the Smart Appliances according to the optimized schedule.
4. **Main Flow**:
   1. The system sends commands to the Smart Appliances to defer loads to low-tariff or high-generation windows.
   2. The system monitors appliance status and adjusts commands as needed.
5. **Alternative Flows**:
   - None.
6. **System Operations**:
   - `controlAppliance(appliance: SmartAppliance, command: ApplianceCommand): Void`