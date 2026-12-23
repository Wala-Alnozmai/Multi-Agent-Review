// File: ResidentTest.java
```java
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
```

// File: PreferenceTest.java
```java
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
```

// File: RegistrationTest.java
```java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrationTest {
    private Registration registration;

    @BeforeEach
    public void setUp() {
        registration = new Registration("Course123", "2023-10-01", "2023-12-31");
    }

    @Test
    public void testGetCourseId() {
        assertEquals("Course123", registration.getCourseId());
    }

    @Test
    public void testGetStartDate() {
        assertEquals("2023-10-01", registration.getStartDate());
    }

    @Test
    public void testGetEndDate() {
        assertEquals("2023-12-31", registration.getEndDate());
    }
}
```

// File: RealTimeDataTest.java
```java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RealTimeDataTest {
    private RealTimeData realTimeData;

    @BeforeEach
    public void setUp() {
        realTimeData = new RealTimeData();
    }

    @Test
    public void testGetTemperature() {
        assertEquals(0.0, realTimeData.getTemperature());
    }

    @Test
    public void testGetHumidity() {
        assertEquals(0.0, realTimeData.getHumidity());
    }

    @Test
    public void testGetLightIntensity() {
        assertEquals(0.0, realTimeData.getLightIntensity());
    }
}
```

// File: AnomalyTest.java
```java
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
```

// File: CourseTest.java
```java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CourseTest {
    private Course course;

    @BeforeEach
    public void setUp() {
        course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
    }

    @Test
    public void testGetCourseId() {
        assertEquals("Course123", course.getCourseId());
    }

    @Test
    public void testGetTitle() {
        assertEquals("Introduction to Java", course.getTitle());
    }

    @Test
    public void testGetStartDate() {
        assertEquals("2023-10-01", course.getStartDate());
    }

    @Test
    public void testGetEndDate() {
        assertEquals("2023-12-31", course.getEndDate());
    }
}
```

// File: ResidentServiceTest.java
```java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ResidentServiceTest {
    private ResidentService residentService;

    @BeforeEach
    public void setUp() {
        residentService = new ResidentService();
    }

    @Test
    public void testRegisterForCourse_Success() {
        Resident resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
        Course course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
        assertTrue(residentService.registerForCourse(resident, course));
    }

    @Test
    public void testRegisterForCourse_Failure() {
        Resident resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
        Course course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
        residentService.registerForCourse(resident, course);
        assertFalse(residentService.registerForCourse(resident, course));
    }
}
```

// File: SystemTest.java
```java
package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class SystemTest {
    private ResidentService residentService;

    @BeforeEach
    public void setUp() {
        residentService = new ResidentService();
    }

    @Test
    public void testEndToEndScenario() {
        Resident resident = new Resident("123", "John Doe", "john.doe@example.com", "password123");
        Course course = new Course("Course123", "Introduction to Java", "2023-10-01", "2023-12-31");
        assertTrue(residentService.registerForCourse(resident, course));
        // Additional steps to simulate real-time data and anomaly detection
    }
}
```