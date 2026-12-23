package shems;

// File: Anomaly.java


import java.time.LocalDateTime;

public class Anomaly {
    private String anomalyId;
    private String type;
    private String severity;
    private LocalDateTime timestamp;

    public Anomaly(String anomalyId, String type, String severity, LocalDateTime timestamp) {
        this.anomalyId = anomalyId;
        this.type = type;
        this.severity = severity;
        this.timestamp = timestamp;
    }

    // other methods...
}
