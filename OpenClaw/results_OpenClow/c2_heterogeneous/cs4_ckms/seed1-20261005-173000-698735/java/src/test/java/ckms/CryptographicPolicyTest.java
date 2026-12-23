package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CryptographicPolicyTest {
    private CryptographicPolicy cryptographicPolicy;

    @BeforeEach
    public void setUp() {
        cryptographicPolicy = new CryptographicPolicy("cryptographicPolicy1");
    }

    @Test
    public void testGetCryptographicPolicyID() {
        assertEquals("cryptographicPolicy1", cryptographicPolicy.getCryptographicPolicyID());
    }

    @Test
    public void testSetCryptographicPolicyID() {
        cryptographicPolicy.setCryptographicPolicyID("cryptographicPolicy2");
        assertEquals("cryptographicPolicy2", cryptographicPolicy.getCryptographicPolicyID());
    }

    @Test
    public void testGetSecurityAdministrator() {
        assertNull(cryptographicPolicy.getSecurityAdministrator());
    }

    @Test
    public void testSetSecurityAdministrator() {
        SecurityAdministrator securityAdministrator = new SecurityAdministrator("admin1");
        cryptographicPolicy.setSecurityAdministrator(securityAdministrator);
        assertEquals(securityAdministrator, cryptographicPolicy.getSecurityAdministrator());
    }
}
