package ckms;

// File: SecurityAdministrator.java


public class SecurityAdministrator   {
    private String administratorId;
    private String name;
    private String email;

    public SecurityAdministrator(String administratorId, String name, String email)   {
        this.administratorId = administratorId;
        this.name = name;
        this.email = email;
    }

    public KeyRequest review()   {
        return new KeyRequest(null);
    }

    public Developer suspend()   {
        return new Developer(null, null, null);
    }

    public VaultPartitionConfig manage()   {
        return new VaultPartitionConfig(null, null, null);
    }

    // getters and setters
}
