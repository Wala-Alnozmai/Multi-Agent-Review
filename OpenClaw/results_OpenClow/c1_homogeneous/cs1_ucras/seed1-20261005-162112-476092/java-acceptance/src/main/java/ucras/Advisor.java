package ucras;

// File: Advisor.java


public class Advisor {
    private String advisorID;
    private String name;

    public Advisor(String advisorID, String name) {
        this.advisorID = advisorID;
        this.name = name;
    }

    public boolean advise(Student student) {
        // Implement advising logic here
        return true;
    }

    public String getAdvisorID() {
        return advisorID;
    }

    public String getName() {
        return name;
    }
}
