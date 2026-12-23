package shems;

// File: SHEMS.java


import java.util.List;

public class SHEMS {
    private List<TariffSignal> tariffSignals;
    private ControlDecision controlDecision;
    private EnergyFlow energyFlow;
    private List<AuditLogEntry> auditLog;
    private List<DailySummary> dailySummaries;

    public SHEMS() {
        tariffSignals = new java.util.ArrayList<>();
        controlDecision = new ControlDecision();
        energyFlow = new EnergyFlow();
        auditLog = new java.util.ArrayList<>();
        dailySummaries = new java.util.ArrayList<>();
    }

    public boolean registerForCourse(String courseID) {
        // implement course registration logic
        return true;
    }

    public void optimizeApplianceScheduling() {
        // implement appliance scheduling optimization logic
    }

    public void detectAnomalies() {
        // implement anomaly detection logic
    }

    public void maintainAuditLog() {
        // implement audit log maintenance logic
    }

    public void produceDailySummaries() {
        // implement daily summaries production logic
    }

    public List<TariffSignal> getTariffSignals() {
        return tariffSignals;
    }

    public void setTariffSignals(List<TariffSignal> tariffSignals) {
        this.tariffSignals = tariffSignals;
    }

    public ControlDecision getControlDecision() {
        return controlDecision;
    }

    public void setControlDecision(ControlDecision controlDecision) {
        this.controlDecision = controlDecision;
    }

    public EnergyFlow getEnergyFlow() {
        return energyFlow;
    }

    public void setEnergyFlow(EnergyFlow energyFlow) {
        this.energyFlow = energyFlow;
    }

    public List<AuditLogEntry> getAuditLog() {
        return auditLog;
    }

    public void setAuditLog(List<AuditLogEntry> auditLog) {
        this.auditLog = auditLog;
    }

    public List<DailySummary> getDailySummaries() {
        return dailySummaries;
    }

    public void setDailySummaries(List<DailySummary> dailySummaries) {
        this.dailySummaries = dailySummaries;
    }
}
