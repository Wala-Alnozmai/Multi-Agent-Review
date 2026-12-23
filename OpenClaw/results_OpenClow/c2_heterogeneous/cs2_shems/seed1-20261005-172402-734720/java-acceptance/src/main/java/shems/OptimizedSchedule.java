package shems;

// File: OptimizedSchedule.java


import java.time.LocalDateTime;

public class OptimizedSchedule {
    private String optimizedScheduleId;
    private String applianceId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;

    public OptimizedSchedule(String optimizedScheduleId, String applianceId, LocalDateTime startTime, LocalDateTime endTime) {
        this.optimizedScheduleId = optimizedScheduleId;
        this.applianceId = applianceId;
        this.startTime = startTime;
        this.endTime = endTime;
    }

    // other methods...
}
