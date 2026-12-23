package ckms;

// File: AuditData.java


public class AuditData   {
    private String dataId;
    private Key key;

    public AuditData(String dataId)   {
        this.dataId = dataId;
    }

    public void record(Key key)   {
        // record key in audit data
    }

    // getters and setters
}
