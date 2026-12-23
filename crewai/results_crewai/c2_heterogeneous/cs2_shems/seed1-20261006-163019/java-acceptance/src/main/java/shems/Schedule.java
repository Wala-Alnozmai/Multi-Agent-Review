package shems;

// File: Schedule.java


import java.time.LocalDateTime;

public class Schedule {
    private String scheduleId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;

    public Schedule(String scheduleId, LocalDateTime startTime, LocalDateTime endTime) {
        this.scheduleId = scheduleId;
        this.startTime = startTime;
        this.endTime = endTime;
    }

    // other methods...
}
