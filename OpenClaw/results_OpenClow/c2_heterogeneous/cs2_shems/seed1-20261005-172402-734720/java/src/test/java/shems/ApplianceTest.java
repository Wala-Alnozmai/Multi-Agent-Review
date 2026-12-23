package shems;

// File: ApplianceTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ApplianceTest {
    private Appliance appliance;

    @BeforeEach
    public void setUp() {
        appliance = new Appliance("1", "Fridge");
    }

    @Test
    public void testApplianceConstructor() {
        assertNotNull(appliance);
        assertEquals("1", appliance.getApplianceId());
        assertEquals("Fridge", appliance.getName());
    }

    // Add more tests for other methods in Appliance
}
