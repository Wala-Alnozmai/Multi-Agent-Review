package shems;

// File: Appliance.java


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
