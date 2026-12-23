// File: StudentTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class StudentTest {
    private Student student;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
    }

    @Test
    public void testGetStudentID() {
        assertEquals("12345", student.getStudentID());
    }

    @Test
    public void testSetStudentID() {
        student.setStudentID("54321");
        assertEquals("54321", student.getStudentID());
    }

    @Test
    public void testGetStudentName() {
        assertEquals("John Doe", student.getStudentName());
    }

    @Test
    public void testSetStudentName() {
        student.setStudentName("Jane Doe");
        assertEquals("Jane Doe", student.getStudentName());
    }

    @Test
    public void testGetStudentEmail() {
        assertEquals("john.doe@example.com", student.getStudentEmail());
    }

    @Test
    public void testSetStudentEmail() {
        student.setStudentEmail("jane.doe@example.com");
        assertEquals("jane.doe@example.com", student.getStudentEmail());
    }
}
```

// File: CourseTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class CourseTest {
    private Course course;

    @BeforeEach
    public void setUp() {
        List<String> prerequisites = Arrays.asList("CS101", "CS102");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, prerequisites);
    }

    @Test
    public void testGetCourseID() {
        assertEquals("CS103", course.getCourseID());
    }

    @Test
    public void testGetCourseName() {
        assertEquals("Data Structures", course.getCourseName());
    }

    @Test
    public void testGetInstructor() {
        assertEquals("Dr. Smith", course.getInstructor());
    }

    @Test
    public void testGetSchedule() {
        assertEquals("MWF 10:00 AM", course.getSchedule());
    }

    @Test
    public void testGetCapacity() {
        assertEquals(30, course.getCapacity());
    }

    @Test
    public void testGetPrerequisites() {
        List<String> expectedPrerequisites = Arrays.asList("CS101", "CS102");
        assertEquals(expectedPrerequisites, course.getPrerequisites());
    }
}
```

// File: EnrollmentTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class EnrollmentTest {
    private Enrollment enrollment;
    private Student student;
    private Course course;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, Arrays.asList("CS101", "CS102"));
        enrollment = new Enrollment("E12345", "12345", "CS103", "Fall2023", EnrollmentStatus.ENROLLED);
    }

    @Test
    public void testGetEnrollmentID() {
        assertEquals("E12345", enrollment.getEnrollmentID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, enrollment.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        enrollment.setStudent(newStudent);
        assertEquals(newStudent, enrollment.getStudent());
    }

    @Test
    public void testGetCourse() {
        assertEquals(course, enrollment.getCourse());
    }

    @Test
    public void testSetCourse() {
        Course newCourse = new Course("CS104", "Algorithms", "Dr. Johnson", "TTh 10:00 AM", 25, Arrays.asList("CS103"));
        enrollment.setCourse(newCourse);
        assertEquals(newCourse, enrollment.getCourse());
    }

    @Test
    public void testGetTermCalendar() {
        assertNotNull(enrollment.getTermCalendar());
    }

    @Test
    public void testSetTermCalendar() {
        TermCalendar newTermCalendar = new TermCalendar("Spring2024");
        enrollment.setTermCalendar(newTermCalendar);
        assertEquals(newTermCalendar, enrollment.getTermCalendar());
    }

    @Test
    public void testGetEnrollmentStatus() {
        assertEquals(EnrollmentStatus.ENROLLED, enrollment.getEnrollmentStatus());
    }

    @Test
    public void testSetEnrollmentStatus() {
        enrollment.setEnrollmentStatus(EnrollmentStatus.WAITLISTED);
        assertEquals(EnrollmentStatus.WAITLISTED, enrollment.getEnrollmentStatus());
    }
}
```

// File: WaitlistTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class WaitlistTest {
    private Waitlist waitlist;
    private Student student;
    private Course course;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, Arrays.asList("CS101", "CS102"));
        waitlist = new Waitlist("W12345", "12345", "CS103", "Fall2023", WaitlistStatus.ON_WAITLIST);
    }

    @Test
    public void testGetWaitlistID() {
        assertEquals("W12345", waitlist.getWaitlistID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, waitlist.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        waitlist.setStudent(newStudent);
        assertEquals(newStudent, waitlist.getStudent());
    }

    @Test
    public void testGetCourse() {
        assertEquals(course, waitlist.getCourse());
    }

    @Test
    public void testSetCourse() {
        Course newCourse = new Course("CS104", "Algorithms", "Dr. Johnson", "TTh 10:00 AM", 25, Arrays.asList("CS103"));
        waitlist.setCourse(newCourse);
        assertEquals(newCourse, waitlist.getCourse());
    }

    @Test
    public void testGetTermCalendar() {
        assertNotNull(waitlist.getTermCalendar());
    }

    @Test
    public void testSetTermCalendar() {
        TermCalendar newTermCalendar = new TermCalendar("Spring2024");
        waitlist.setTermCalendar(newTermCalendar);
        assertEquals(newTermCalendar, waitlist.getTermCalendar());
    }

    @Test
    public void testGetWaitlistStatus() {
        assertEquals(WaitlistStatus.ON_WAITLIST, waitlist.getWaitlistStatus());
    }

    @Test
    public void testSetWaitlistStatus() {
        waitlist.setWaitlistStatus(WaitlistStatus.ENROLLED);
        assertEquals(WaitlistStatus.ENROLLED, waitlist.getWaitlistStatus());
    }
}
```

// File: TermCalendarTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class TermCalendarTest {
    private TermCalendar termCalendar;

    @BeforeEach
    public void setUp() {
        termCalendar = new TermCalendar("Fall2023");
    }

    @Test
    public void testGetTermID() {
        assertEquals("Fall2023", termCalendar.getTermID());
    }

    @Test
    public void testGetCalendarDays() {
        assertNotNull(termCalendar.getCalendarDays());
    }

    @Test
    public void testGetEnrollments() {
        assertNotNull(termCalendar.getEnrollments("CS103"));
    }

    @Test
    public void testGetWaitlists() {
        assertNotNull(termCalendar.getWaitlists("CS103"));
    }

    @Test
    public void testAddEnrollment() {
        Enrollment enrollment = new Enrollment("E12345", "12345", "CS103", "Fall2023", EnrollmentStatus.ENROLLED);
        termCalendar.addEnrollment(enrollment);
        assertNotNull(termCalendar.getEnrollments("CS103"));
    }

    @Test
    public void testAddWaitlist() {
        Waitlist waitlist = new Waitlist("W12345", "12345", "CS103", "Fall2023", WaitlistStatus.ON_WAITLIST);
        termCalendar.addWaitlist(waitlist);
        assertNotNull(termCalendar.getWaitlists("CS103"));
    }
}
```

// File: RegistrationHoldTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrationHoldTest {
    private RegistrationHold registrationHold;
    private Student student;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        registrationHold = new RegistrationHold("RH12345", "12345", "Financial Aid");
    }

    @Test
    public void testGetRegistrationHoldID() {
        assertEquals("RH12345", registrationHold.getRegistrationHoldID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, registrationHold.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        registrationHold.setStudent(newStudent);
        assertEquals(newStudent, registrationHold.getStudent());
    }

    @Test
    public void testGetHoldReason() {
        assertEquals("Financial Aid", registrationHold.getHoldReason());
    }

    @Test
    public void testSetHoldReason() {
        registrationHold.setHoldReason("Health Issues");
        assertEquals("Health Issues", registrationHold.getHoldReason());
    }
}
```

// File: ApprovalRequestTest.java
```java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

public class ApprovalRequestTest {
    private ApprovalRequest approvalRequest;
    private Student student;
    private Course course;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS103", "Data Structures", "Dr. Smith", "MWF 10:00 AM", 30, Arrays.asList("CS101", "CS102"));
        approvalRequest = new ApprovalRequest("AR12345", "12345", "CS103", "Need to drop CS101", ApprovalDecision.APPROVED);
    }

    @Test
    public void testGetApprovalRequestID() {
        assertEquals("AR12345", approvalRequest.getApprovalRequestID());
    }

    @Test
    public void testGetStudent() {
        assertEquals(student, approvalRequest.getStudent());
    }

    @Test
    public void testSetStudent() {
        Student newStudent = new Student("54321", "Jane Doe", "jane.doe@example.com");
        approvalRequest.setStudent(newStudent);
        assertEquals(newStudent, approvalRequest.getStudent());
    }

    @Test
    public void testGetCourse() {
        assertEquals(course, approvalRequest.getCourse());
    }

    @Test
    public void testSetCourse() {
        Course newCourse = new Course("CS104", "Algorithms", "Dr. Johnson", "TTh 10:00 AM", 25, Arrays.asList("CS103"));
        approvalRequest.setCourse(newCourse);
        assertEquals(newCourse, approvalRequest.getCourse());
    }

    @Test
    public void testGetReason() {
        assertEquals("Need to drop CS101", approvalRequest.getReason());
    }

    @Test
    public void testSetReason() {
        approvalRequest.setReason("Health Issues");
        assertEquals("Health Issues", approvalRequest.getReason());
    }

    @Test
    public void testGetAdvisorDecision() {
        assertEquals(ApprovalDecision.APPROVED, approvalRequest.getAdvisorDecision());
    }

    @Test
    public void testSetAdvisorDecision() {
        approvalRequest.setAdvisorDecision(ApprovalDecision.DENIED);
        assertEquals(ApprovalDecision.DENIED, approvalRequest.getAdvisorDecision());
    }

    @Test
    public void testGetTermCalendar() {
        assertNotNull(approvalRequest.getTermCalendar());
    }

    @Test
    public void testSetTermCalendar() {
        TermCalendar newTermCalendar = new TermCalendar("Spring2024");
        approvalRequest.setTermCalendar(newTermCalendar);
        assertEquals(newTermCalendar, approvalRequest.getTermCalendar());
    }
}
```