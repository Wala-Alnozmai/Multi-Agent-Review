package shems;

// File: Preferences.java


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
