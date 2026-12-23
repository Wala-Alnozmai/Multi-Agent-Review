# CS2 (SHEMS) — Ground-Truth Notes for Grading

Reference anchor for the validity metric. Not passed to agents; used by the
evaluator (and Config 3 controller ledger) to judge artifact quality.

## Expected actors
- Resident
- Utility (external tariff provider)
- Weather Service (external forecast provider)

## Expected core domain concepts (T4 classes)
- Household (id, residentIds[], preferences)
- SolarPanel (id, ratedPowerW, currentOutputW)
- Battery (id, capacityKwh, socKwh, minSocKwh, maxSocKwh)
- Appliance (id, type, deferable: boolean, constraints)
- TariffSignal (source, validFrom, validTo, pricePerKwh)
- Forecast (source, generatedAt, solarKwh[], demandKwh[])
- Schedule (windowStart, windowEnd, applianceActions[])
- ControlDecision (id, timestamp, action, rationale, source: auto|override)
- AnomalyAlert (id, type, severity, timestamp, acknowledged)
- AuditLog (entryId, timestamp, actor, action, detail)

## Expected system operations (T5)
- getRealTimeState(residentId: String): EnergyState
- setPreferences(residentId: String, prefs: Map): boolean
- optimizeSchedule(window: Interval): Schedule
- overrideSchedule(residentId: String, action: Action): boolean
- applyControlDecision(decisionId: String): boolean
- detectAnomaly(state: EnergyState): List<AnomalyAlert>
- ingestTariff(signal: TariffSignal): boolean
- ingestForecast(forecast: Forecast): boolean
- getDailySummary(residentId: String, date: Date): Summary

## Key behavioral invariants (T8/T9 semantic validity)
- Battery SOC never drops below minSocKwh or exceeds maxSocKwh.
- EV reaches the resident-specified minimum charge before its deadline.
- Deferable appliances are shifted only within resident comfort/cost bounds.
- Overrides are logged, timestamped, and expire after the current window
  unless explicitly pinned.
- Control decisions respect hard physical and grid-export constraints.
- Third-party API access uses scoped tokens; no long-term secret storage.

## Notes on alignment with baseline findings
- Expected weak non-interactive performance on T8/T9 (mirrors SWS: T8=0, T9=0
  in the reference paper) — the system where heterogeneity + controller should
  show the largest gains.
- Modeling tasks (T6, T7) likely need many review iterations / may still be
  partially rejected (mirrors SWS T6/T7 = 5 iterations, rejected).
