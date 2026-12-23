package ckms;

// File: ckms/KeyTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyTest {
    private Key key;

    @BeforeEach
    void setUp() {
        key = new Key("keyId", "status");
    }

    @Test
    void testIssueCredential() {
        // Test credential issuance
        key.issueCredential();
    }

    @Test
    void testStoreKey() {
        // Test key storage
        key.storeKey();
    }
}
