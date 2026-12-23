package ckms;

// File: KeyEvent.java


public class KeyEvent   {
    private String eventId;
    private String eventType;
    private String timestamp;
    private Key key;

    public KeyEvent(String eventId, String eventType, String timestamp)   {
        this.eventId = eventId;
        this.eventType = eventType;
        this.timestamp = timestamp;
    }

    public void compliesWith(CryptographicPolicy cryptographicPolicy)   {
        // check if event complies with policy
    }

    public void affects(Key key)   {
        // check if event affects key
    }

    // getters and setters
}
