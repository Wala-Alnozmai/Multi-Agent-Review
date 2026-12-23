package ckms;

// File: KeyRequest.java


import java.util.List;
import java.util.Date;

public class KeyRequest {
    private String keyRequestId;
    private String status;
    private List<KeyRequest> pendingRequests;

    public KeyRequest(String keyRequestId, String status) {
        this.keyRequestId = keyRequestId;
        this.status = status;
        this.pendingRequests = new ArrayList<>();
    }

    public void requestKey(Developer dev) {
        // Implement the logic for requesting a key
    }

    public String getStatusLabel() {
        return status;
    }
}
