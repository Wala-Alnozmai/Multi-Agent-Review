package shems;

// File: AnomalyTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class AnomalyTest {
    private Anomaly anomaly;

    @BeforeEach
    public void setUp() {
        LocalDateTime timestamp = LocalDateTime.now();
        anomaly = new Anomaly("1", "Overheating", "High", timestamp);
    }

    @Test
    public void testAnomalyConstructor() {
        assertNotNull(anomaly);
        assertEquals("1", anomaly.getAnomalyId());
        assertEquals("Overheating", anomaly.getType());
        assertEquals("High", anomaly.getSeverity());
        assertEquals(timestamp, anomaly.getTimestamp());
    }

    // Add more tests for other methods in Anomaly
}
