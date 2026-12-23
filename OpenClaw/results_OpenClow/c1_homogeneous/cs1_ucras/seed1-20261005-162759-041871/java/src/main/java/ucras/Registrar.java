package ucras;

// File: Registrar.java


import java.util.List;

public class Registrar {
    private String registrarID;
    private String name;

    public Registrar(String registrarID, String name) {
        this.registrarID = registrarID;
        this.name = name;
    }

    public boolean manageCourse(Course course) {
        // Implement course management logic here
        return true;
    }

    public boolean registerStudent(Student student) {
        // Implement registration logic here
        return true;
    }

    public boolean dropStudent(Student student) {
        // Implement drop student logic here
        return true;
    }

    public boolean isCourseAvailable(Course course) {
        // Implement availability logic here
        return true;
    }

    public boolean addPrerequisite(Course course, Course prerequisite) {
        // Implement prerequisite addition logic here
        return true;
    }

    public String getRegistarID() {
        return registrarID;
    }

    public String getName() {
        return name;
    }
}
