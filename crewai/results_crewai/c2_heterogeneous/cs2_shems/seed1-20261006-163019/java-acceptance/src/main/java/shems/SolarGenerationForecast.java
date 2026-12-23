package shems;

// File: SolarGenerationForecast.java


import java.time.LocalDateTime;
import java.math.BigDecimal;

public class SolarGenerationForecast {
    private String forecastId;
    private LocalDateTime time;
    private BigDecimal generation;

    public SolarGenerationForecast(String forecastId, LocalDateTime time, BigDecimal generation) {
        this.forecastId = forecastId;
        this.time = time;
        this.generation = generation;
    }

    // other methods...
}
