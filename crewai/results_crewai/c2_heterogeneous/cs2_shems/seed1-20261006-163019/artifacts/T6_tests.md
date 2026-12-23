```java
// File: ResidentTest.java
package shems;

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

// File: ApplianceTest.java
package shems;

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

// File: ScheduleTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class ScheduleTest {
    private Schedule schedule;

    @BeforeEach
    public void setUp() {
        LocalDateTime startTime = LocalDateTime.now();
        LocalDateTime endTime = startTime.plusHours(1);
        schedule = new Schedule("1", startTime, endTime);
    }

    @Test
    public void testScheduleConstructor() {
        assertNotNull(schedule);
        assertEquals("1", schedule.getScheduleId());
        assertEquals(schedule.getStartTime(), schedule.getEndTime().minusHours(1));
    }

    // Add more tests for other methods in Schedule
}

// File: OptimizedScheduleTest.java
package shems;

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

// File: ResidentPreferencesTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentPreferencesTest {
    private ResidentPreferences preferences;

    @BeforeEach
    public void setUp() {
        preferences = new ResidentPreferences("123", "20-25", new BigDecimal("100.00"), true);
    }

    @Test
    public void testResidentPreferencesConstructor() {
        assertNotNull(preferences);
        assertEquals("123", preferences.getResidentId());
        assertEquals("20-25", preferences.getTargetTempRange());
        assertEquals(new BigDecimal("100.00"), preferences.getMaxDailySpend());
        assertTrue(preferences.isEvChargeBefore());
    }

    // Add more tests for other methods in ResidentPreferences
}

// File: TariffSignalTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class TariffSignalTest {
    private TariffSignal tariffSignal;

    @BeforeEach
    public void setUp() {
        LocalDateTime time = LocalDateTime.now();
        tariffSignal = new TariffSignal("1", time, new BigDecimal("0.10"));
    }

    @Test
    public void testTariffSignalConstructor() {
        assertNotNull(tariffSignal);
        assertEquals("1", tariffSignal.getTariffSignalId());
        assertEquals(time, tariffSignal.getTime());
        assertEquals(new BigDecimal("0.10"), tariffSignal.getPrice());
    }

    // Add more tests for other methods in TariffSignal
}

// File: SolarGenerationForecastTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class SolarGenerationForecastTest {
    private SolarGenerationForecast forecast;

    @BeforeEach
    public void setUp() {
        LocalDateTime time = LocalDateTime.now();
        forecast = new SolarGenerationForecast("1", time, new BigDecimal("100.00"));
    }

    @Test
    public void testSolarGenerationForecastConstructor() {
        assertNotNull(forecast);
        assertEquals("1", forecast.getForecastId());
        assertEquals(time, forecast.getTime());
        assertEquals(new BigDecimal("100.00"), forecast.getGeneration());
    }

    // Add more tests for other methods in SolarGenerationForecast
}

// File: EnergyDataTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class EnergyDataTest {
    private EnergyData energyData;

    @BeforeEach
    public void setUp() {
        LocalDateTime timestamp = LocalDateTime.now();
        energyData = new EnergyData("1", new BigDecimal("100.00"), new BigDecimal("50.00"), timestamp);
    }

    @Test
    public void testEnergyDataConstructor() {
        assertNotNull(energyData);
        assertEquals("1", energyData.getEnergyDataId());
        assertEquals(new BigDecimal("100.00"), energyData.getConsumption());
        assertEquals(new BigDecimal("50.00"), energyData.getGeneration());
        assertEquals(timestamp, energyData.getTimestamp());
    }

    // Add more tests for other methods in EnergyData
}

// File: AnomalyTest.java
package shems;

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

// File: ControlDecisionTest.java
package shems;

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

// File: EnergyFlowTest.java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class EnergyFlowTest {
    private EnergyFlow energyFlow;

    @BeforeEach
    public void setUp() {
        LocalDateTime timestamp = LocalDateTime.now();
        energyFlow = new EnergyFlow("1", "1", new BigDecimal("100.00"), "In", timestamp);
    }

    @Test
    public void testEnergyFlowConstructor() {
        assertNotNull(energyFlow);
        assertEquals("1", energyFlow.getEnergyFlowId());
        assertEquals("1", energyFlow.getApplianceId());
        assertEquals(new BigDecimal("100.00"), energyFlow.getEnergy());
        assertEquals("In", energyFlow.getDirection());
        assertEquals(timestamp, energyFlow.getTimestamp());
    }

    // Add more tests for other methods in EnergyFlow
}
```