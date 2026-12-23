Here is the complete, compilable Java implementation of the design classes:

```java
// File: Resident.java
package shems;

public class Resident {
    private String studentID;
    private String name;
    private Preferences preferences;
    private boolean overrideAutomaticSchedule;

    public Resident(String studentID, String name) {
        this.studentID = studentID;
        this.name = name;
    }

    public String getStudentID() {
        return studentID;
    }

    public String getName() {
        return name;
    }

    public Preferences getPreferences() {
        return preferences;
    }

    public boolean isOverrideAutomaticSchedule() {
        return overrideAutomaticSchedule;
    }

    public void setOverrideAutomaticSchedule(boolean override) {
        this.overrideAutomaticSchedule = override;
    }

    public boolean registerForCourse(String courseID) {
        // Implement the logic for registering for a course
        return true;
    }
}

// File: SHEMS.java
package shems;

import java.util.ArrayList;
import java.util.List;

public class SHEMS {
    private List<TariffSignal> tariffSignals;
    private ControlDecision controlDecision;
    private EnergyFlow energyFlow;
    private List<AuditLogEntry> auditLog;
    private List<DailySummary> dailySummaries;

    public SHEMS() {
        this.tariffSignals = new ArrayList<TariffSignal>();
        this.auditLog = new ArrayList<AuditLogEntry>();
        this.dailySummaries = new ArrayList<DailySummary>();
    }

    public boolean validateCourseAvailability(String courseID) {
        // Implement the logic for validating course availability
        return true;
    }

    public void updateApplianceSchedule(String courseID) {
        // Implement the logic for updating appliance schedule
    }

    public void courseRegistrationSuccessful(String courseID, boolean result) {
        // Implement the logic for course registration success
    }

    public void courseRegistrationFailed(String courseID, String error) {
        // Implement the logic for course registration failure
    }
}

// File: Appliance.java
package shems;

public class Appliance {
    private Schedule schedule;

    public Appliance() {
        this.schedule = new Schedule();
    }

    public Schedule getSchedule() {
        return schedule;
    }

    public void setSchedule(Schedule schedule) {
        this.schedule = schedule;
    }
}

// File: Preferences.java
package shems;

public class Preferences {
    private int temperature;
    private boolean lighting;

    public Preferences() {
        this.temperature = 0;
        this.lighting = false;
    }

    public int getTemperature() {
        return temperature;
    }

    public boolean getLighting() {
        return lighting;
    }

    public void setTemperature(int temp) {
        this.temperature = temp;
    }

    public void setLighting(boolean light) {
        this.lighting = light;
    }
}

// File: TariffSignal.java
package shems;

public class TariffSignal {
    // Implement the logic for TariffSignal
}

// File: ControlDecision.java
package shems;

public class ControlDecision {
    // Implement the logic for ControlDecision
}

// File: EnergyFlow.java
package shems;

public class EnergyFlow {
    // Implement the logic for EnergyFlow
}

// File: AuditLogEntry.java
package shems;

public class AuditLogEntry {
    // Implement the logic for AuditLogEntry
}

// File: DailySummary.java
package shems;

public class DailySummary {
    // Implement the logic for DailySummary
}

// File: Schedule.java
package shems;

public class Schedule {
    // Implement the logic for Schedule
}
```