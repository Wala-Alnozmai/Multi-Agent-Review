package ckms;

// File: ComplianceReport.java


public class ComplianceReport   {
    private String reportId;
    private Key key;

    public ComplianceReport(String reportId)   {
        this.reportId = reportId;
    }

    public void include(Key key)   {
        // include key in report
    }

    // getters and setters
}
