package ckms;

// File: Developer.java


public class Developer   {
    private String developerId;
    private String name;
    private String email;

    public Developer(String developerId, String name, String email)   {
        this.developerId = developerId;
        this.name = name;
        this.email = email;
    }

    public Key develop(String keyType, String algorithm, String intendedUse, String rotationSchedule, String expirationDate)   {
        return new Key(null, keyType, algorithm, intendedUse, rotationSchedule, expirationDate, null, null, null, null, null, null, null);
    }

    // getters and setters
}
