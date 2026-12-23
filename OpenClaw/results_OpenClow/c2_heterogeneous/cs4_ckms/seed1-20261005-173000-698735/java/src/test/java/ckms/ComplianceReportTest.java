package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ComplianceReportTest {
    private ComplianceReport complianceReport;

    @BeforeEach
    public void setUp() {
        complianceReport = new ComplianceReport("complianceReport1");
    }

    @Test
    public void testGetComplianceReportID() {
        assertEquals("complianceReport1", complianceReport.getComplianceReportID());
    }

    @Test
    public void testSetComplianceReportID() {
        complianceReport.setComplianceReportID("complianceReport2");
        assertEquals("complianceReport2", complianceReport.getComplianceReportID());
    }
}
