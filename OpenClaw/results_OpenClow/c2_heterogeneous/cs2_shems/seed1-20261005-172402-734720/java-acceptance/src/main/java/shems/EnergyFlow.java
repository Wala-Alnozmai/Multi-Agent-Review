package shems;

// File: EnergyFlow.java


import java.time.LocalDateTime;
import java.math.BigDecimal;

public class EnergyFlow {
    private String energyFlowId;
    private String applianceId;
    private BigDecimal energy;
    private String direction;
    private LocalDateTime timestamp;

    public EnergyFlow(String energyFlowId, String applianceId, BigDecimal energy, String direction, LocalDateTime timestamp) {
        this.energyFlowId = energyFlowId;
        this.applianceId = applianceId;
        this.energy = energy;
        this.direction = direction;
        this.timestamp = timestamp;
    }

    // other methods...
}
