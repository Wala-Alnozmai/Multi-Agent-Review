@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/sequences/master/sequences.puml

sequenceDiagram
    participant Student as "Student"
    participant Course as "Course"

    alt Register for Course
        Student->>Course: registerForCourse(courseID: String)
        Course->>Student: courseEnrolled(courseID: String)
    end

    alt Drop Course
        Student->>Course: dropCourse(courseID: String)
        Course->>Student: courseDropped(courseID: String)
    end

    alt Enroll in Course
        Student->>Course: enrollInCourse(courseID: String)
        Course->>Student: studentEnrolled(courseID: String)
    end

@enduml

@startuml
class Student {
    +studentID: String
    +name: String
    +email: String
    +registerForCourse(courseID: String): boolean
    +dropCourse(courseID: String): void
    +enrollInCourse(courseID: String): void
    constructor(studentID: String, name: String, email: String)
    -getStudentID(): String
    -getName(): String
    -getEmail(): String
    -setStudentID(studentID: String): void
    -setName(name: String): void
    -setEmail(email: String): void
}

class Course {
    +courseID: String
    +name: String
    +instructor: String
    +department: String
    +capacity: int
    +prerequisites: List<String>
    +registerForCourse(student: Student): boolean
    +dropCourse(student: Student): void
    +enrollInCourse(student: Student): void
    constructor(courseID: String, name: String, instructor: String, department: String, capacity: int, prerequisites: List<String>)
    -getCourseID(): String
    -getName(): String
    -getInstructor(): String
    -getDepartment(): String
    -getCapacity(): int
    -getPrerequisites(): List<String>
    -setCourseID(courseID: String): void
    -setName(name: String): void
    -setInstructor(instructor: String): void
    -setDepartment(department: String): void
    -setCapacity(capacity: int): void
    -setPrerequisites(prerequisites: List<String>): void
}

Student -- "enrolls in" Course: 1..*
@enduml