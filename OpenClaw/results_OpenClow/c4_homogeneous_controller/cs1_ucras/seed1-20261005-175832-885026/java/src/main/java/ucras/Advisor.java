package ucras;

import java.util.List;
import java.util.Date;

public class Advisor {
    private String advisorID;
    private String adviseeID;

    public Advisor(String advisorID) {
        this.advisorID = advisorID;
        this.adviseeID = "";
    }

    public String getAdvisorID() {
        return advisorID;
    }

    public String getAdviseeID() {
        return adviseeID;
    }

    public boolean advisee(Student student) {
        // Implement advising logic here
        return true;
    }

    public Student getAdvisee() {
        // Implement advisee retrieval logic here
        return new Student("StudentID");
    }
}

// File: ucras/Registrar.java
package ucras;

import java.util.List;
