package shems;

// File: ApplianceTest.java


import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ApplianceTest {

    @Test
    void testGetSchedule() {
        Appliance appliance = new Appliance();
        assertNotNull(appliance.getSchedule());
    }

    @Test
    void testSetSchedule() {
        Appliance appliance = new Appliance();
        Schedule schedule = new Schedule();
        appliance.setSchedule(schedule);
        assertEquals(schedule, appliance.getSchedule());
    }
}
