package shems;

import java.util.List;

public class Resident {
    private String residentId;
    private String name;
    private String email;
    private String password;
    private Preference preferences;
    private List<Registration> registrations;
    private RealTimeData realTimeData;
    private List<Anomaly> anomalies;

    public Resident(String residentId, String name, String email, String password) {
        this.residentId = residentId;
        this.name = name;
        this.email = email;
        this.password = password;
    }

    public String getResidentId() {
        return residentId;
    }

    public String getName() {
        return name;
    }

    public String getEmail() {
        return email;
    }

    public String getPassword() {
        return password;
    }

    public Preference getPreferences() {
        return preferences;
    }

    public List<Registration> getRegistrations() {
        return registrations;
    }

    public RealTimeData getRealTimeData() {
        return realTimeData;
    }

    public List<Anomaly> getAnomalies() {
        return anomalies;
    }
}
