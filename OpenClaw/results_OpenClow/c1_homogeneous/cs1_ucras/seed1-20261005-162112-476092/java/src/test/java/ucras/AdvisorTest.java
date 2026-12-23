package ucras;

// File: AdvisorTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AdvisorTest {
    private Advisor advisor;

    @BeforeEach
    void setup() {
        advisor = new Advisor("A101", "John Smith");
    }

    @Test
    void testGetAdvisorID() {
        assertEquals("A101", advisor.getAdvisorID());
    }

    @Test
    void testGetName() {
        assertEquals("John Smith", advisor.getName());
    }
}
