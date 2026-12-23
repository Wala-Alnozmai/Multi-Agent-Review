package shems;

// File: ResidentTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentTest {
    private Resident resident;

    @BeforeEach
    public void setUp() {
        resident = new Resident("123", "password");
    }

    @Test
    public void testResidentConstructor() {
        assertNotNull(resident);
        assertEquals("123", resident.getResidentId());
        assertEquals("password", resident.getPassword());
    }

    // Add more tests for other methods in Resident
}
