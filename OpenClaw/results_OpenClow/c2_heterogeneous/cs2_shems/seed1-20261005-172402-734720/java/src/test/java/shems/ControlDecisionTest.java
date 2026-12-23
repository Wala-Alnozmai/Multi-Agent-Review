package shems;

// File: ControlDecisionTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class ControlDecisionTest {
    private ControlDecision decision;

    @BeforeEach
    public void setUp() {
        LocalDateTime timestamp = LocalDateTime.now();
        decision = new ControlDecision("1", "1", "On", timestamp);
    }

    @Test
    public void testControlDecisionConstructor() {
        assertNotNull(decision);
        assertEquals("1", decision.getDecisionId());
        assertEquals("1", decision.getApplianceId());
        assertEquals("On", decision.getCommand());
        assertEquals(timestamp, decision.getTimestamp());
    }

    // Add more tests for other methods in ControlDecision
}
