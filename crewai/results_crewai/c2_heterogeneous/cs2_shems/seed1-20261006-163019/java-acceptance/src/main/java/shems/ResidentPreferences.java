package shems;

// File: ResidentPreferences.java


import java.math.BigDecimal;

public class ResidentPreferences {
    private String residentId;
    private String targetTempRange;
    private BigDecimal maxDailySpend;
    private boolean evChargeBefore;

    public ResidentPreferences(String residentId, String targetTempRange, BigDecimal maxDailySpend, boolean evChargeBefore) {
        this.residentId = residentId;
        this.targetTempRange = targetTempRange;
        this.maxDailySpend = maxDailySpend;
        this.evChargeBefore = evChargeBefore;
    }

    // other methods...
}
