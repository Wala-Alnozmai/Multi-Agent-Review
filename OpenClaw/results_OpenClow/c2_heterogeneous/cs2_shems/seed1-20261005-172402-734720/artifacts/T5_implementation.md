```java
// File: Resident.java
package shems;

import java.util.List;

public class Resident {
    private String residentId;
    private String password;
    private List<Appliance> appliances;
    private List<Schedule> schedules;
    private List<OptimizedSchedule> optimizedSchedules;
    private ResidentPreferences preferences;
    private List<TariffSignal> tariffSignals;
    private List<SolarGenerationForecast> solarGenerationForecasts;
    private List<EnergyData> energyData;
    private List<Anomaly> anomalies;
    private List<ControlDecision> controlDecisions;
    private List<EnergyFlow> energyFlows;

    public Resident(String residentId, String password) {
        this.residentId = residentId;
        this.password = password;
    }

    // other methods...
}

// File: Appliance.java
package shems;

public class Appliance {
    private String applianceId;
    private String name;

    public Appliance(String applianceId, String name) {
        this.applianceId = applianceId;
        this.name = name;
    }

    // other methods...
}

// File: Schedule.java
package shems;

import java.time.LocalDateTime;

public class Schedule {
    private String scheduleId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;

    public Schedule(String scheduleId, LocalDateTime startTime, LocalDateTime endTime) {
        this.scheduleId = scheduleId;
        this.startTime = startTime;
        this.endTime = endTime;
    }

    // other methods...
}

// File: OptimizedSchedule.java
package shems;

import java.time.LocalDateTime;

public class OptimizedSchedule {
    private String optimizedScheduleId;
    private String applianceId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;

    public OptimizedSchedule(String optimizedScheduleId, String applianceId, LocalDateTime startTime, LocalDateTime endTime) {
        this.optimizedScheduleId = optimizedScheduleId;
        this.applianceId = applianceId;
        this.startTime = startTime;
        this.endTime = endTime;
    }

    // other methods...
}

// File: ResidentPreferences.java
package shems;

import java.math.BigDecimal;

public class ResidentPreferences {
    private String residentId;
    private String targetTempRange;
    private BigDecimal maxDailySpend;
    private boolean evChargeBefore;

    public ResidentPreferences(String residentId, String targetTempRange, BigDecimal maxDailySpend, boolean evChargeBefore) {
        this.residentId = residentId;
        this.targetTempRange = targetTempRange;
        this.maxDailySpend = maxDailySpend;
        this.evChargeBefore = evChargeBefore;
    }

    // other methods...
}

// File: TariffSignal.java
package shems;

import java.time.LocalDateTime;
import java.math.BigDecimal;

public class TariffSignal {
    private String tariffSignalId;
    private LocalDateTime time;
    private BigDecimal price;

    public TariffSignal(String tariffSignalId, LocalDateTime time, BigDecimal price) {
        this.tariffSignalId = tariffSignalId;
        this.time = time;
        this.price = price;
    }

    // other methods...
}

// File: SolarGenerationForecast.java
package shems;

import java.time.LocalDateTime;
import java.math.BigDecimal;

public class SolarGenerationForecast {
    private String forecastId;
    private LocalDateTime time;
    private BigDecimal generation;

    public SolarGenerationForecast(String forecastId, LocalDateTime time, BigDecimal generation) {
        this.forecastId = forecastId;
        this.time = time;
        this.generation = generation;
    }

    // other methods...
}

// File: EnergyData.java
package shems;

import java.time.LocalDateTime;
import java.math.BigDecimal;

public class EnergyData {
    private String energyDataId;
    private BigDecimal consumption;
    private BigDecimal generation;
    private LocalDateTime timestamp;

    public EnergyData(String energyDataId, BigDecimal consumption, BigDecimal generation, LocalDateTime timestamp) {
        this.energyDataId = energyDataId;
        this.consumption = consumption;
        this.generation = generation;
        this.timestamp = timestamp;
    }

    // other methods...
}

// File: Anomaly.java
package shems;

import java.time.LocalDateTime;

public class Anomaly {
    private String anomalyId;
    private String type;
    private String severity;
    private LocalDateTime timestamp;

    public Anomaly(String anomalyId, String type, String severity, LocalDateTime timestamp) {
        this.anomalyId = anomalyId;
        this.type = type;
        this.severity = severity;
        this.timestamp = timestamp;
    }

    // other methods...
}

// File: ControlDecision.java
package shems;

import java.time.LocalDateTime;

public class ControlDecision {
    private String decisionId;
    private String applianceId;
    private String command;
    private LocalDateTime timestamp;

    public ControlDecision(String decisionId, String applianceId, String command, LocalDateTime timestamp) {
        this.decisionId = decisionId;
        this.applianceId = applianceId;
        this.command = command;
        this.timestamp = timestamp;
    }

    // other methods...
}

// File: EnergyFlow.java
package shems;

import java.time.LocalDateTime;
import java.math.BigDecimal;

public class EnergyFlow {
    private String energyFlowId;
    private String applianceId;
    private BigDecimal energy;
    private String direction;
    private LocalDateTime timestamp;

    public EnergyFlow(String energyFlowId, String applianceId, BigDecimal energy, String direction, LocalDateTime timestamp) {
        this.energyFlowId = energyFlowId;
        this.applianceId = applianceId;
        this.energy = energy;
        this.direction = direction;
        this.timestamp = timestamp;
    }

    // other methods...
}
```