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
