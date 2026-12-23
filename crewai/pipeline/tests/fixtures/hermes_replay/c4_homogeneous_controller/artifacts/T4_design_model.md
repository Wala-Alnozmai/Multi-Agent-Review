@startuml
sequenceDiagram
participant Student as "Student"
participant Course as "Course"
participant Advisor as "Advisor"
participant Registrar as "Registrar"

note "Register for Course" as "registerForCourse"
Student->>Course: registerForCourse(courseID: String)
Course->>Student: courseEnrolled(courseID: String)
Student->>Course: getCourseSchedule(courseID: String)
Course->>Student: schedule(courseID: String, date: Date)
Student->>Course: isCourseFull(courseID: String)
Course->>Student: capacity(courseID: String, capacity: int)

note "Get Course Schedule" as "getCourseSchedule"
Student->>Course: getCourseSchedule(courseID: String)
Course->>Student: schedule(courseID: String, date: Date)

note "Get Advisor" as "getAdvisor"
Student->>Advisor: getAdvisor(advisorId: String)
Advisor->>Student: advisee(advisorId: String, studentId: String)

note "Get Course Prerequisites" as "getCoursePrerequisites"
Course->>Course: getCoursePrerequisites(courseID: String)
Course->>Course: prerequisites(courseID: String, prerequisites: List<Course>)

@enduml

@startuml
class Student {
  +studentID: String
  +courseID: String
  +registerForCourse(courseID: String): boolean
  +getCourseSchedule(courseID: String): Date
  +isCourseFull(courseID: String): boolean
  +getAdvisor(): Advisor
  +getCoursePrerequisites(courseID: String): List<Course>
}

class Course {
  +courseID: String
  +instructor: String
  +schedule: Date
  +capacity: int
  +prerequisites: List<Course>
  +enrollStudent(student: Student): boolean
  +getSchedule(): Date
  +isFull(): boolean
  +getPrerequisites(): List<Course>
}

class Advisor {
  +advisorID: String
  +adviseeID: String
  +advisee(student: Student): boolean
  +getAdvisee(): Student
}

class Registrar {
  +registrarID: String
  +manageCourse(course: Course): boolean
  +getCourses(): List<Course>
}

Student -- Course: enrolls in
Advisor -- Student: advises
Registrar -- Course: manages
Course -- Course: has prerequisites

@enduml