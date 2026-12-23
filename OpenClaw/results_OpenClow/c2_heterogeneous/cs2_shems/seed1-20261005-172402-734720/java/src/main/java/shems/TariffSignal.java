package shems;

// File: TariffSignal.java


import java.time.LocalDateTime;
import java.math.BigDecimal;

public class TariffSignal {
    private String tariffSignalId;
    private LocalDateTime time;
    private BigDecimal price;

    public TariffSignal(String tariffSignalId, LocalDateTime time, BigDecimal price) {
        this.tariffSignalId = tariffSignalId;
        this.time = time;
        this.price = price;
    }

    // other methods...
}
