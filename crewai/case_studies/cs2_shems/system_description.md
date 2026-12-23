# CS2: Smart Home Energy Management System (SHEMS)

## System Description (input to T1)

The Smart Home Energy Management System (SHEMS) coordinates energy production,
storage, and consumption across a connected household. The household includes
rooftop solar panels, a home battery, grid connection, and smart appliances
(HVAC, water heater, EV charger, dishwasher, washer/dryer). Residents use a
mobile app to view real-time generation, consumption, and battery state of
charge, and to set comfort and cost preferences (e.g., target temperature range,
maximum electricity spend per day, preferred EV charge-before time).

SHEMS continuously forecasts near-term solar generation and household demand.
Based on resident preferences and real-time tariff signals from the utility, it
optimizes appliance scheduling: deferable loads (dishwasher, washer/dryer, EV
charging) are shifted to low-tariff or high-generation windows, and the battery
is charged from solar surplus or cheap grid power and discharged during
high-tariff peaks to minimize cost and carbon. Residents can override an
automatic schedule at any time; overrides are logged and expire after the
current optimization window unless pinned.

The system must operate safely and autonomously: it respects hard constraints
such as battery state-of-charge limits, appliance physical constraints (e.g., EV
must reach a minimum charge by the resident-specified deadline), and grid
export limits. It detects anomalies (unexpected consumption spikes, inverter
faults, battery degradation) and alerts residents. For security and privacy,
device control requires authenticated resident credentials; third-party
integrations (utility tariff API, weather forecast API) use scoped tokens with
explicit consent. The system maintains an audit log of all control decisions and
energy flows for transparency and debugging, and produces daily summaries
(energy self-sufficiency ratio, cost saved vs. naive schedule, carbon avoided).

## Why this domain

- **Emerging / real-time / physically complex** — mirrors the SWS+FODS
  spectrum role: continuous optimization, external API integration (tariff,
  weather), hard safety constraints, and real-time control. Expected to stress
  non-interactive agents (parallel to SWS's low non-interactive validity,
  especially T8/T9 = 0 in the reference paper) and to benefit most from
  review/heterogeneity in later tasks.
- Clearly distinct subject matter from TORS, SWS, FODS, and UCRAS.
