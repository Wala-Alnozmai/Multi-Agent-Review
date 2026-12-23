package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentTest {
    private Resident resident;

    @BeforeEach
    public void setUp() {
        resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
    }

    @Test
    public void testGetResidentId() {
        assertEquals("123", resident.getResidentId());
    }

    @Test
    public void testGetName() {
        assertEquals("John Doe", resident.getName());
    }

    @Test
    public void testGetEmail() {
        assertEquals("john.doe@example.com", resident.getEmail());
    }

    @Test
    public void testGetPassword() {
        assertEquals("password123", resident.getPassword());
    }

    @Test
    public void testGetPreferences() {
        assertNull(resident.getPreferences());
    }

    @Test
    public void testGetRegistrations() {
        assertNull(resident.getRegistrations());
    }

    @Test
    public void testGetRealTimeData() {
        assertNull(resident.getRealTimeData());
    }

    @Test
    public void testGetAnomalies() {
        assertNull(resident.getAnomalies());
    }
}
