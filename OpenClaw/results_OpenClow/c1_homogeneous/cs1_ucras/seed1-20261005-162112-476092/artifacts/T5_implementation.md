Here is the complete, compilable Java implementation of the design classes:

```java
// File: Student.java
package ucras;

public class Student {
    private String studentID;
    private String name;
    private String major;

    public Student(String studentID, String name, String major) {
        this.studentID = studentID;
        this.name = name;
        this.major = major;
    }

    public boolean registerForCourse(String courseID) {
        // Implement registration logic here
        return true;
    }

    public boolean dropCourse(String courseID) {
        // Implement drop course logic here
        return true;
    }

    public String getStudentID() {
        return studentID;
    }

    public String getName() {
        return name;
    }

    public String getMajor() {
        return major;
    }
}
```

```java
// File: Course.java
package ucras;

import java.util.List;

public class Course {
    private String courseID;
    private String name;
    private int credits;
    private List<Course> prerequisites;
    private int capacity;

    public Course(String courseID, String name, int credits, int capacity) {
        this.courseID = courseID;
        this.name = name;
        this.credits = credits;
        this.capacity = capacity;
        this.prerequisites = new java.util.ArrayList<>();
    }

    public boolean registerStudent(Student student) {
        // Implement registration logic here
        return true;
    }

    public boolean dropStudent(Student student) {
        // Implement drop student logic here
        return true;
    }

    public boolean isCourseAvailable() {
        // Implement availability logic here
        return true;
    }

    public boolean addPrerequisite(String courseID, Course prerequisite) {
        // Implement prerequisite addition logic here
        return true;
    }

    public String getCourseID() {
        return courseID;
    }

    public String getName() {
        return name;
    }

    public int getCredits() {
        return credits;
    }

    public List<Course> getPrerequisites() {
        return prerequisites;
    }

    public int getCapacity() {
        return capacity;
    }
}
```

```java
// File: Advisor.java
package ucras;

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
```

```java
// File: Registrar.java
package ucras;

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
```

Note that the implementation of the business logic methods (e.g., `registerForCourse`, `dropCourse`, `addPrerequisite`, etc.) is left to the reader, as it depends on the specific requirements of the system.