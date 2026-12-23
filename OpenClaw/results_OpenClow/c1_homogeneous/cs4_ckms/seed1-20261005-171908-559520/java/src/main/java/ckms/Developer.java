package ckms;

// File: Developer.java


public class Developer {
    private String developerId;
    private String identity;

    public Developer(String developerId, String identity) {
        this.developerId = developerId;
        this.identity = identity;
    }

    public void enrollIn(Key key) {
        // Implement the logic for enrolling in a course
    }

    public String getDeveloperId() {
        return developerId;
    }

    public String getIdentity() {
        return identity;
    }
}
