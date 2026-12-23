package ckms;

// File: AuditorTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AuditorTest {
    private Auditor auditor;

    @BeforeEach
    void setUp() {
        auditor = new Auditor("testAccount");
    }

    @Test
    void testReviewsKeyOperations() {
        // Test reviewing key operations
        auditor.reviewsKeyOperations(new Key("testKeyId", "testKeyMaterial", "testStatus"));
    }

    @Test
    void testGetAccount() {
        assertEquals("testAccount", auditor.getAccount());
    }

    @Test
    void testSetAccount() {
        auditor.setAccount("newAccount");
        assertEquals("newAccount", auditor.getAccount());
    }
}
