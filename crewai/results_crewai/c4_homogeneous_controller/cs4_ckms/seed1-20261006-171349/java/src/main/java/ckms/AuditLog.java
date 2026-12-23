package ckms;

// File: ckms/AuditLog.java


import java.util.Date;

public class AuditLog {
    private String logId;
    private String logEntry;
    private Date timestamp;

    public AuditLog(String logId, String logEntry, Date timestamp) {
        this.logId = logId;
        this.logEntry = logEntry;
        this.timestamp = timestamp;
    }

    public String getLogId() {
        return logId;
    }

    public void setLogId(String logId) {
        this.logId = logId;
    }

    public String getLogEntry() {
        return logEntry;
    }

    public void setLogEntry(String logEntry) {
        this.logEntry = logEntry;
    }

    public Date getTimestamp() {
        return timestamp;
    }

    public void setTimestamp(Date timestamp) {
        this.timestamp = timestamp;
    }

    public void logAudit() {
        // Implement audit log logic
    }
}
