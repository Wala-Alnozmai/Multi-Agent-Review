package ckms;

// File: ComplianceReportTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ComplianceReportTest {
    private ComplianceReport report;

    @BeforeEach
    public void setUp() {
        report = new ComplianceReport("1");
    }

    @Test
    public void testInclude_Success() {
        Key key = new Key("1", "RSA", "AES", "Encryption", "Monthly", "2024-12-31", null, null, null, null, null, null, null);
        report.include(key);
        // Assuming include method does not return anything, so we check if key is included in report
        assertTrue(report.getKey() != null);
    }
}
