package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AnomalyTest {
    private Anomaly anomaly;

    @BeforeEach
    public void setUp() {
        anomaly = new Anomaly("Temperature", "High", "2023-10-01");
    }

    @Test
    public void testGetType() {
        assertEquals("Temperature", anomaly.getType());
    }

    @Test
    public void testGetSeverity() {
        assertEquals("High", anomaly.getSeverity());
    }

    @Test
    public void testGetTimestamp() {
        assertEquals("2023-10-01", anomaly.getTimestamp());
    }
}
