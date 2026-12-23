package shems;

// File: EnergyData.java


import java.time.LocalDateTime;
import java.math.BigDecimal;

public class EnergyData {
    private String energyDataId;
    private BigDecimal consumption;
    private BigDecimal generation;
    private LocalDateTime timestamp;

    public EnergyData(String energyDataId, BigDecimal consumption, BigDecimal generation, LocalDateTime timestamp) {
        this.energyDataId = energyDataId;
        this.consumption = consumption;
        this.generation = generation;
        this.timestamp = timestamp;
    }

    // other methods...
}
