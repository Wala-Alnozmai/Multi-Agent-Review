package shems;

// File: Resident.java


import java.time.LocalTime;
import java.util.List;

public class Resident {
    private String account;
    private Preferences preferences;
    private Range comfortTemperatureRange;
    private int targetTemperature;
    private int maximumElectricitySpendPerDay;
    private LocalTime preferredEVChargeBeforeTime;

    public Resident(String account, Preferences preferences, Range comfortTemperatureRange, int targetTemperature, int maximumElectricitySpendPerDay, LocalTime preferredEVChargeBeforeTime) {
        this.account = account;
        this.preferences = preferences;
        this.comfortTemperatureRange = comfortTemperatureRange;
        this.targetTemperature = targetTemperature;
        this.maximumElectricitySpendPerDay = maximumElectricitySpendPerDay;
        this.preferredEVChargeBeforeTime = preferredEVChargeBeforeTime;
    }

    public boolean registerForCourse(String courseID) {
        // implement course registration logic
        return true;
    }

    public EnergyStatus viewEnergyStatus() {
        // implement energy status view logic
        return new EnergyStatus();
    }

    public void overrideSHEMS() {
        // implement SHEMS override logic
    }

    public String getAccount() {
        return account;
    }

    public void setAccount(String account) {
        this.account = account;
    }

    public Preferences getPreferences() {
        return preferences;
    }

    public void setPreferences(Preferences preferences) {
        this.preferences = preferences;
    }

    public Range getComfortTemperatureRange() {
        return comfortTemperatureRange;
    }

    public void setComfortTemperatureRange(Range comfortTemperatureRange) {
        this.comfortTemperatureRange = comfortTemperatureRange;
    }

    public int getTargetTemperature() {
        return targetTemperature;
    }

    public void setTargetTemperature(int targetTemperature) {
        this.targetTemperature = targetTemperature;
    }

    public int getMaximumElectricitySpendPerDay() {
        return maximumElectricitySpendPerDay;
    }

    public void setMaximumElectricitySpendPerDay(int maximumElectricitySpendPerDay) {
        this.maximumElectricitySpendPerDay = maximumElectricitySpendPerDay;
    }

    public LocalTime getPreferredEVChargeBeforeTime() {
        return preferredEVChargeBeforeTime;
    }

    public void setPreferredEVChargeBeforeTime(LocalTime preferredEVChargeBeforeTime) {
        this.preferredEVChargeBeforeTime = preferredEVChargeBeforeTime;
    }
}
