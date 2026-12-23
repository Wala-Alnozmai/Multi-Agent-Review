package ucras;

import java.util.List;
import java.util.Date;

public class Registrar {
    private String registrarID;

    public Registrar(String registrarID) {
        this.registrarID = registrarID;
    }

    public String getRegistrarID() {
        return registrarID;
    }

    public boolean manageCourse(Course course) {
        // Implement course management logic here
        return true;
    }

    public List<Course> getCourses() {
        // Implement course retrieval logic here
        return List.of(new Course("CourseID"));
    }
}
