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
