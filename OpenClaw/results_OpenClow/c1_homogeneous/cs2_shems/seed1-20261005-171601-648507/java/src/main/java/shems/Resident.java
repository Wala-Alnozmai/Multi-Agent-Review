package shems;

import java.util.List;

public class Resident {
    private String studentID;
    private Preferences preferences;
    private Overrides overrides;
    private Utility utility;
    private WeatherForecastAPI weatherForecastAPI;
    private UtilityTariffAPI utilityTariffAPI;

    public Resident(String studentID, Preferences preferences, Overrides overrides) {
        this.studentID = studentID;
        this.preferences = preferences;
        this.overrides = overrides;
    }

    public boolean registerForCourse(String courseID) {
        // implement course registration logic
        return true;
    }

    public WeatherForecast getForecast() {
        return weatherForecastAPI.getForecast();
    }

    public UtilityTariff getTariff() {
        return utilityTariffAPI.getTariff();
    }

    public List<UtilityTariffSignals> getTariffSignals() {
        return utility.getTariffSignals();
    }
}

// File: shems/Preferences.java
package shems;
