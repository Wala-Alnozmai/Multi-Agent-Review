```
// File: DeveloperTest.java
package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class DeveloperTest {
    private Developer developer;

    @BeforeEach
    void setUp() {
        developer = new Developer("testAccount", "testKeyRequestId");
    }

    @Test
    void testRegisterForCourse_Success() {
        assertTrue(developer.registerForCourse("testCourseID"));
    }

    @Test
    void testRegisterForCourse_Failure() {
        // Test failure scenario
        assertFalse(developer.registerForCourse(null));
    }

    @Test
    void testGetAccount() {
        assertEquals("testAccount", developer.getAccount());
    }

    @Test
    void testGetKeyRequestId() {
        assertEquals("testKeyRequestId", developer.getKeyRequestId());
    }

    @Test
    void testSetAccount() {
        developer.setAccount("newAccount");
        assertEquals("newAccount", developer.getAccount());
    }

    @Test
    void testSetKeyRequestId() {
        developer.setKeyRequestId("newKeyRequestId");
        assertEquals("newKeyRequestId", developer.getKeyRequestId());
    }
}

// File: SecurityAdministratorTest.java
package ckms;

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

// File: AuditorTest.java
package ckms;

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

// File: KeyTest.java
package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyTest {
    private Key key;

    @BeforeEach
    void setUp() {
        key = new Key("testKeyId", "testKeyMaterial", "testStatus");
    }

    @Test
    void testGetKeyId() {
        assertEquals("testKeyId", key.getKeyId());
    }

    @Test
    void testGetKeyMaterial() {
        assertEquals("testKeyMaterial", key.getKeyMaterial());
    }

    @Test
    void testGetStatus() {
        assertEquals("testStatus", key.getStatus());
    }

    @Test
    void testSetKeyId() {
        key.setKeyId("newKeyId");
        assertEquals("newKeyId", key.getKeyId());
    }

    @Test
    void testSetKeyMaterial() {
        key.setKeyMaterial("newKeyMaterial");
        assertEquals("newKeyMaterial", key.getKeyMaterial());
    }

    @Test
    void testSetStatus() {
        key.setStatus("newStatus");
        assertEquals("newStatus", key.getStatus());
    }
}

// File: KeyRequestTest.java
package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class KeyRequestTest {
    private KeyRequest keyRequest;

    @BeforeEach
    void setUp() {
        keyRequest = new KeyRequest("testRequestId", "testStatus");
    }

    @Test
    void testGetRequestId() {
        assertEquals("testRequestId", keyRequest.getRequestId());
    }

    @Test
    void testGetStatus() {
        assertEquals("testStatus", keyRequest.getStatus());
    }

    @Test
    void testSetRequestId() {
        keyRequest.setRequestId("newRequestId");
        assertEquals("newRequestId", keyRequest.getRequestId());
    }

    @Test
    void testSetStatus() {
        keyRequest.setStatus("newStatus");
        assertEquals("newStatus", keyRequest.getStatus());
    }
}

// File: VaultTest.java
package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VaultTest {
    private Vault vault;

    @BeforeEach
    void setUp() {
        vault = new Vault();
    }

    @Test
    void testStoresKey() {
        Key key = new Key("testKeyId", "testKeyMaterial", "testStatus");
        vault.stores(key);
        assertEquals(1, vault.getKeys().size());
    }

    @Test
    void testGetKeys() {
        assertEquals(0, vault.getKeys().size());
    }
}
```