package ckms;

// File: AuditLogExport.java


import java.util.List;

public class AuditLogExport   {
    private String exportId;
    private List<Key> keys;

    public AuditLogExport(String exportId)   {
        this.exportId = exportId;
    }

    public void prepareForExport()   {
        // prepare for export
    }

    // getters and setters
}
