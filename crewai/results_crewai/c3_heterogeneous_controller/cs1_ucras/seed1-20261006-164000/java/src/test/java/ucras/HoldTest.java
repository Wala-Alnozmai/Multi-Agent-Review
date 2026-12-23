package ucras;

// File: HoldTest.java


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
