package shems;

// File: OptimizedScheduleTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class OptimizedScheduleTest {
    private OptimizedSchedule optimizedSchedule;

    @BeforeEach
    public void setUp() {
        LocalDateTime startTime = LocalDateTime.now();
        LocalDateTime endTime = startTime.plusHours(1);
        optimizedSchedule = new OptimizedSchedule("1", "1", startTime, endTime);
    }

    @Test
    public void testOptimizedScheduleConstructor() {
        assertNotNull(optimizedSchedule);
        assertEquals("1", optimizedSchedule.getOptimizedScheduleId());
        assertEquals("1", optimizedSchedule.getApplianceId());
        assertEquals(optimizedSchedule.getStartTime(), optimizedSchedule.getEndTime().minusHours(1));
    }

    // Add more tests for other methods in OptimizedSchedule
}
