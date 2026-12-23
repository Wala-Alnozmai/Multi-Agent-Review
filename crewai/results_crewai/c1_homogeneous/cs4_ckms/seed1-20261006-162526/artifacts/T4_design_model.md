@startuml

**registerForCourse**
autonumber

Developer d
KeyRequest kr
Key k
Vault v

d -> kr: requestsKey
kr -> k: hasKey
k -> v: stores

alt isKeyAvailable
    k -> v: isKeyAvailable
    if (isKeyAvailable) then
        kr -> k: requestKey
        k -> v: stores
    else
        kr -> d: keyNotAvailable
    end
end

@enduml

@startuml

**reviewKeyRequest**
autonumber

SecurityAdministrator sa
KeyRequest kr
Key k
Vault v

sa -> kr: reviewsKeyRequest
kr -> k: hasKey
k -> v: stores

alt isKeyAvailable
    k -> v: isKeyAvailable
    if (isKeyAvailable) then
        kr -> k: requestKey
        k -> v: stores
    else
        kr -> sa: keyNotAvailable
    end
end

@enduml

@startuml

**reviewKeyOperations**
autonumber

Auditor a
Key k
Vault v

a -> k: reviewsKeyOperations
k -> v: stores

@enduml

@startuml

**getKey**
autonumber

Developer d
Key k
Vault v

d -> v: getKey
v -> k: stores

@enduml

@startuml

**storeKey**
autonumber

Key k
Vault v

k -> v: storeKey
v -> k: stores

@enduml

@startuml

**design class diagram**
class Developer {
  +account: String
  +keyRequestId: String
  +registerForCourse(courseID: String): boolean
  +getKey(): Key
  +getAccount(): String
  +getKeyRequestId(): String
  #getters and setters
}

class SecurityAdministrator {
  +account: String
  +reviewsKeyRequest(keyRequest: KeyRequest): void
  +getAccount(): String
  #getters and setters
}

class Auditor {
  +account: String
  +reviewsKeyOperations(key: Key): void
  +getAccount(): String
  #getters and setters
}

class Key {
  +keyId: String
  +keyMaterial: String
  +status: String
  +getKeyId(): String
  +getKeyMaterial(): String
  +getStatus(): String
  #getters and setters
}

class KeyRequest {
  +requestId: String
  +status: String
  +hasStatus(): String
  +getRequestId(): String
  +getStatus(): String
  #getters and setters
}

class Vault {
  +keyId: String
  +keyMaterial: String
  +status: String
  +stores(key: Key): void
  +getKeyId(): String
  +getKeyMaterial(): String
  +getStatus(): String
  #getters and setters
}

Developer -- requestsKey : 1
SecurityAdministrator -- reviewsKeyRequest : 1
Auditor -- reviewsKeyOperations : 1
Key -- belongsTo : 1
KeyRequest -- hasStatus : 1
Vault -- stores : 1..*

@enduml