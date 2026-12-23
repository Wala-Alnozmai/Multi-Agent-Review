package ckms;

// File: VaultPartitionConfigTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultPartitionConfigTest {
    private VaultPartitionConfig config;

    @BeforeEach
    public void setUp() {
        config = new VaultPartitionConfig("1", "1", "Partition1");
    }

    @Test
    public void testManage_Success() {
        SecurityAdministrator admin = new SecurityAdministrator("1", "Jane Doe", "jane.doe@example.com");
        VaultPartitionConfig managedConfig = admin.manage();
        assertNotNull(managedConfig);
        assertNull(managedConfig.getPartitionId());
        assertNull(managedConfig.getVaultId());
        assertNull(managedConfig.getPartitionName());
    }
}
