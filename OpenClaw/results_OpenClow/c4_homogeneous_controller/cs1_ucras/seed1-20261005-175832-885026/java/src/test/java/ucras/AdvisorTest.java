package ucras;

import org.junit.jupiter.api.*;

public class AdvisorTest {

    @BeforeEach
    void setUp() {
        // No setup required
    }

    @Test
    void testAdvisorConstructor() {
        String advisorID = "AdvisorID";
        Advisor advisor = new Advisor(advisorID);
        assertEquals(advisorID, advisor.getAdvisorID());
        assertEquals("", advisor.getAdviseeID());
    }

    @Test
    void testAdvisee() {
        Advisor advisor = new Advisor("AdvisorID");
        Student student = new Student("StudentID", "CourseID");
        assertTrue(advisor.advisee(student));
    }

    @Test
    void testGetAdvisee() {
        Advisor advisor = new Advisor("AdvisorID");
        assertEquals(new Student("StudentID"), advisor.getAdvisee());
    }
}

// File: ucras/RegistrarTest.java
package ucras;

import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
