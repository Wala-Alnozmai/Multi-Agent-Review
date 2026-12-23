```java
// File: StudentTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class StudentTest {
    private Student student;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
    }

    @Test
    public void testRegisterForCourse_Success() {
        Registration registration = student.registerForCourse("CS101");
        assertNotNull(registration);
        assertEquals("CS101", registration.getCourse().getCourseID());
    }

    @Test
    public void testDropFromCourse_Success() {
        Registration registration = student.registerForCourse("CS101");
        student.dropFromCourse("CS101");
        assertNull(student.getEnrollments().stream().filter(r -> r.getCourse().getCourseID().equals("CS101")).findFirst().orElse(null));
    }

    @Test
    public void testApplyHold_Success() {
        student.applyHold("Financial", "Insufficient funds");
        assertNotNull(student.getHolds().stream().filter(h -> h.getHoldType().equals("Financial")).findFirst().orElse(null));
    }
}

// File: RegistrationTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RegistrationTest {
    private Student student;
    private Course course;
    private Registration registration;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS101", "Introduction to Computer Science");
        registration = new Registration(student, course, true);
    }

    @Test
    public void testSubmitOverrideRequest_Success() {
        OverrideRequest overrideRequest = registration.submitOverrideRequest(true);
        assertNotNull(overrideRequest);
        assertTrue(overrideRequest.hasOverrideRequest());
    }

    @Test
    public void testSetEnrollmentStatus_Success() {
        registration.setEnrollmentStatus(false);
        assertFalse(registration.getEnrollmentStatus());
    }
}

// File: WaitlistTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class WaitlistTest {
    private Student student;
    private Course course;
    private Waitlist waitlist;

    @BeforeEach
    public void setUp() {
        student = new Student("12345", "John Doe", "john.doe@example.com");
        course = new Course("CS101", "Introduction to Computer Science");
        waitlist = new Waitlist(student, course, 1);
    }

    @Test
    public void testGetStudent_Success() {
        assertEquals(student, waitlist.getStudent());
    }

    @Test
    public void testGetCourse_Success() {
        assertEquals(course, waitlist.getCourse());
    }

    @Test
    public void testGetPosition_Success() {
        assertEquals(1, waitlist.getPosition());
    }
}

// File: HoldTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class HoldTest {
    private Hold hold;

    @BeforeEach
    public void setUp() {
        hold = new Hold("Financial", new Student("12345", "John Doe", "john.doe@example.com"), "Insufficient funds");
    }

    @Test
    public void testGetHoldType_Success() {
        assertEquals("Financial", hold.getHoldType());
    }

    @Test
    public void testGetStudent_Success() {
        assertEquals("12345", hold.getStudent().getStudentId());
    }

    @Test
    public void testGetReason_Success() {
        assertEquals("Insufficient funds", hold.getReason());
    }
}

// File: OverrideRequestTest.java
package ucras;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class OverrideRequestTest {
    private OverrideRequest overrideRequest;

    @BeforeEach
    public void setUp() {
        overrideRequest = new OverrideRequest(new Student("12345", "John Doe", "john.doe@example.com"), new Course("CS101", "Introduction to Computer Science"), true);
    }

    @Test
    public void testGetStudent_Success() {
        assertEquals("12345", overrideRequest.getStudent().getStudentId());
    }

    @Test
    public void testGetCourse_Success() {
        assertEquals("CS101", overrideRequest.getCourse().getCourseID());
    }

    @Test
    public void testGetAdvisorDecision_Success() {
        assertTrue(overrideRequest.getAdvisorDecision());
    }
}
```