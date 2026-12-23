package shems;

// File: ControlDecision.java


import java.time.LocalDateTime;

public class ControlDecision {
    private String decisionId;
    private String applianceId;
    private String command;
    private LocalDateTime timestamp;

    public ControlDecision(String decisionId, String applianceId, String command, LocalDateTime timestamp) {
        this.decisionId = decisionId;
        this.applianceId = applianceId;
        this.command = command;
        this.timestamp = timestamp;
    }

    // other methods...
}
