package ckms;

import java.util.ArrayList;
import java.util.List;

public class Developer {
    private String developerID;
    private List<KeyRequest> keyRequests;

    public Developer(String developerID) {
        this.developerID = developerID;
        this.keyRequests = new ArrayList<>();
    }

    public String getDeveloperID() {
        return developerID;
    }

    public void setDeveloperID(String developerID) {
        this.developerID = developerID;
    }

    public KeyRequest submitKeyRequest(Key key) {
        KeyRequest keyRequest = new KeyRequest(key, this);
        keyRequests.add(keyRequest);
        return keyRequest;
    }
}
