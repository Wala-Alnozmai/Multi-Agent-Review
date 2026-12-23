package ckms;

// File: KeyRequest.java


public class KeyRequest   {
    private String keyRequestId;
    private Key key;
    private KeyEvent keyEvent;

    public KeyRequest(String keyRequestId)   {
        this.keyRequestId = keyRequestId;
    }

    public Key associate()   {
        return new Key(null, null, null, null, null, null, null, null, null, null, null, null, null);
    }

    public KeyEvent generate()   {
        return new KeyEvent(null, null, null);
    }

    // getters and setters
}
