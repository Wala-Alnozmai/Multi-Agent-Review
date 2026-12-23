package shems;

// File: Resident.java


import java.util.List;

public class Resident {
    private String residentId;
    private String password;
    private List<Appliance> appliances;
    private List<Schedule> schedules;
    private List<OptimizedSchedule> optimizedSchedules;
    private ResidentPreferences preferences;
    private List<TariffSignal> tariffSignals;
    private List<SolarGenerationForecast> solarGenerationForecasts;
    private List<EnergyData> energyData;
    private List<Anomaly> anomalies;
    private List<ControlDecision> controlDecisions;
    private List<EnergyFlow> energyFlows;

    public Resident(String residentId, String password) {
        this.residentId = residentId;
        this.password = password;
    }

    // other methods...
}
