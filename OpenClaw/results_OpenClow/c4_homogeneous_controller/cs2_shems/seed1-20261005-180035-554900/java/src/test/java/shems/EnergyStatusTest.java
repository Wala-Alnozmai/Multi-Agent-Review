package shems;

// File: EnergyStatusTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class EnergyStatusTest {
    private EnergyStatus energyStatus;

    @BeforeEach
    void setup() {
        energyStatus = new EnergyStatus();
    }

    @Test
    void testGetGeneration() {
        assertEquals(0, energyStatus.getGeneration());
    }

    @Test
    void testSetGeneration() {
        energyStatus.setGeneration(1);
        assertEquals(1, energyStatus.getGeneration());
    }

    @Test
    void testGetConsumption() {
        assertEquals(0, energyStatus.getConsumption());
    }

    @Test
    void testSetConsumption() {
        energyStatus.setConsumption(1);
        assertEquals(1, energyStatus.getConsumption());
    }

    @Test
    void testGetBatteryStateOfCharge() {
        assertEquals(0, energyStatus.getBatteryStateOfCharge());
    }

    @Test
    void testSetBatteryStateOfCharge() {
        energyStatus.setBatteryStateOfCharge(1);
        assertEquals(1, energyStatus.getBatteryStateOfCharge());
    }

    @Test
    void testGetEnergyStatus() {
        assertEquals(energyStatus, energyStatus.getEnergyStatus());
    }
}
