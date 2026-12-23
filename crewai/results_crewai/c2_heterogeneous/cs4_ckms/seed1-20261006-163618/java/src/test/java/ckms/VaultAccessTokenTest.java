package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultAccessTokenTest {
    private VaultAccessToken vaultAccessToken;

    @BeforeEach
    public void setUp() {
        vaultAccessToken = new VaultAccessToken("vaultAccessToken1");
    }

    @Test
    public void testGetVaultAccessTokenID() {
        assertEquals("vaultAccessToken1", vaultAccessToken.getVaultAccessTokenID());
    }

    @Test
    public void testSetVaultAccessTokenID() {
        vaultAccessToken.setVaultAccessTokenID("vaultAccessToken2");
        assertEquals("vaultAccessToken2", vaultAccessToken.getVaultAccessTokenID());
    }
}
