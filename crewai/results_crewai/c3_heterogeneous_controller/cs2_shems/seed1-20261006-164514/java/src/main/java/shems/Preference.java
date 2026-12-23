package shems;

public class Preference {
    private Resident resident;
    private String comfortPreference;
    private String costPreference;

    public Preference(Resident resident, String comfortPreference, String costPreference) {
        this.resident = resident;
        this.comfortPreference = comfortPreference;
        this.costPreference = costPreference;
    }

    public Resident getResident() {
        return resident;
    }

    public String getComfortPreference() {
        return comfortPreference;
    }

    public String getCostPreference() {
        return costPreference;
    }
}
