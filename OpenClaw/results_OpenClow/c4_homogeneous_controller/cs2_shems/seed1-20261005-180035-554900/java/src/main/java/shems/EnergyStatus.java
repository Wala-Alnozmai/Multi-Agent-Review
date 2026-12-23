package shems;

// File: EnergyStatus.java


public class EnergyStatus {
    private int generation;
    private int consumption;
    private int batteryStateOfCharge;

    public EnergyStatus() {
        generation = 0;
        consumption = 0;
        batteryStateOfCharge = 0;
    }

    public int getGeneration() {
        return generation;
    }

    public void setGeneration(int generation) {
        this.generation = generation;
    }

    public int getConsumption() {
        return consumption;
    }

    public void setConsumption(int consumption) {
        this.consumption = consumption;
    }

    public int getBatteryStateOfCharge() {
        return batteryStateOfCharge;
    }

    public void setBatteryStateOfCharge(int batteryStateOfCharge) {
        this.batteryStateOfCharge = batteryStateOfCharge;
    }

    public EnergyStatus getEnergyStatus() {
        return this;
    }
}
