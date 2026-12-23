package shems;

// File: Preferences.java


public class Preferences {
    private Range temperatureRange;
    private int electricitySpendLimit;
    private LocalTime EVChargeTime;

    public Preferences(Range temperatureRange, int electricitySpendLimit, LocalTime EVChargeTime) {
        this.temperatureRange = temperatureRange;
        this.electricitySpendLimit = electricitySpendLimit;
        this.EVChargeTime = EVChargeTime;
    }

    public Range getTemperatureRange() {
        return temperatureRange;
    }

    public void setTemperatureRange(Range temperatureRange) {
        this.temperatureRange = temperatureRange;
    }

    public int getElectricitySpendLimit() {
        return electricitySpendLimit;
    }

    public void setElectricitySpendLimit(int electricitySpendLimit) {
        this.electricitySpendLimit = electricitySpendLimit;
    }

    public LocalTime getEVChargeTime() {
        return EVChargeTime;
    }

    public void setEVChargeTime(LocalTime EVChargeTime) {
        this.EVChargeTime = EVChargeTime;
    }
}
