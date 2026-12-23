package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class PreferenceTest {
    private Resident resident;
    private Preference preference;

    @BeforeEach
    public void setUp() {
        resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
        preference = new Preference(resident, "Comfortable", "Affordable");
    }

    @Test
    public void testGetResident() {
        assertEquals(resident, preference.getResident());
    }

    @Test
    public void testGetComfortPreference() {
        assertEquals("Comfortable", preference.getComfortPreference());
    }

    @Test
    public void testGetCostPreference() {
        assertEquals("Affordable", preference.getCostPreference());
    }
}
