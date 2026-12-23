package shems;

// File: ScheduleTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class ScheduleTest {
    private Schedule schedule;

    @BeforeEach
    public void setUp() {
        LocalDateTime startTime = LocalDateTime.now();
        LocalDateTime endTime = startTime.plusHours(1);
        schedule = new Schedule("1", startTime, endTime);
    }

    @Test
    public void testScheduleConstructor() {
        assertNotNull(schedule);
        assertEquals("1", schedule.getScheduleId());
        assertEquals(schedule.getStartTime(), schedule.getEndTime().minusHours(1));
    }

    // Add more tests for other methods in Schedule
}
