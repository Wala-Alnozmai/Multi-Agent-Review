package ckms;

// File: SecurityAdministratorTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class SecurityAdministratorTest {
    private SecurityAdministrator securityAdministrator;

    @BeforeEach
    void setUp() {
        securityAdministrator = new SecurityAdministrator("testAccount");
    }

    @Test
    void testReviewsKeyRequest() {
        // Test reviewing a key request
        securityAdministrator.reviewsKeyRequest(new KeyRequest("testRequestId", "testStatus"));
    }

    @Test
    void testGetAccount() {
        assertEquals("testAccount", securityAdministrator.getAccount());
    }

    @Test
    void testSetAccount() {
        securityAdministrator.setAccount("newAccount");
        assertEquals("newAccount", securityAdministrator.getAccount());
    }
}
