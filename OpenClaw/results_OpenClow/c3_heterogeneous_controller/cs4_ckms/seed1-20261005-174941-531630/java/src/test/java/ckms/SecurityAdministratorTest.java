package ckms;

// File: SecurityAdministratorTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class SecurityAdministratorTest {
    private SecurityAdministrator admin;

    @BeforeEach
    public void setUp() {
        admin = new SecurityAdministrator("1", "Jane Doe", "jane.doe@example.com");
    }

    @Test
    public void testReview_Success() {
        KeyRequest request = admin.review();
        assertNotNull(request);
        assertNull(request.getKey());
        assertNull(request.getKeyEvent());
    }

    @Test
    public void testSuspend_Success() {
        Developer developer = admin.suspend();
        assertNotNull(developer);
        assertNull(developer.getDeveloperId());
        assertNull(developer.getName());
        assertNull(developer.getEmail());
    }

    @Test
    public void testManage_Success() {
        VaultPartitionConfig config = admin.manage();
        assertNotNull(config);
        assertNull(config.getPartitionId());
        assertNull(config.getVaultId());
        assertNull(config.getPartitionName());
    }
}
