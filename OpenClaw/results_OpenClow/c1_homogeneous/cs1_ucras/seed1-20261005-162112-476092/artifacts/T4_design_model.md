@startuml

**Sequence Diagrams**

**registerForCourse**
@startuml
sequenceDiagram
participant "Student"
participant "Course"
participant "Registrar"

Student->>Course: registerForCourse(courseID: String)
Course->>Registrar: registerStudent(student: Student)
Registrar->>Course: isCourseAvailable(course: Course)
Course->>Student: courseAvailabilityResult(bool)
Student->>Course: confirmRegistration(course: Course)
Course->>Student: registrationConfirmation(bool)

@enduml

**dropCourse**
@startuml
sequenceDiagram
participant "Student"
participant "Course"
participant "Registrar"

Student->>Course: dropCourse(courseID: String)
Course->>Registrar: dropStudent(student: Student)
Registrar->>Course: isCourseAvailable(course: Course)
Course->>Student: courseAvailabilityResult(bool)
Student->>Course: confirmDrop(course: Course)
Course->>Student: dropConfirmation(bool)

@enduml

**addPrerequisite**
@startuml
sequenceDiagram
participant "Course"
participant "Course"
participant "Registrar"

Course->>Course: addPrerequisite(courseID: String, prerequisite: Course)
Course->>Registrar: addPrerequisite(course: Course, prerequisite: Course)
Registrar->>Course: validatePrerequisite(course: Course, prerequisite: Course)
Course->>Course: prerequisiteAdded(bool)
Course->>Course: notifyStudents(course: Course)

@enduml

**Design Class Diagram**
@startuml
class Student {
  +studentID: String
  +name: String
  +major: String
  +registerForCourse(courseID: String): boolean
  +dropCourse(courseID: String): boolean
  +getStudentID(): String
  +getName(): String
  +getMajor(): String
  #getStudentID(): String
  #getName(): String
  #getMajor(): String
}

class Course {
  +courseID: String
  +name: String
  +credits: int
  +prerequisites: List<Course>
  +capacity: int
  +registerStudent(student: Student): boolean
  +dropStudent(student: Student): boolean
  +isCourseAvailable(): boolean
  +addPrerequisite(courseID: String, prerequisite: Course): boolean
  +getCourseID(): String
  +getName(): String
  +getCredits(): int
  +getPrerequisites(): List<Course>
  +getCapacity(): int
  #getCourseID(): String
  #getName(): String
  #getCredits(): int
  #getPrerequisites(): List<Course>
  #getCapacity(): int
}

class Advisor {
  +advisorID: String
  +name: String
  +advise(student: Student): boolean
  +getAdvisorID(): String
  +getName(): String
  #getAdvisorID(): String
  #getName(): String
}

class Registrar {
  +registrarID: String
  +name: String
  +manageCourse(course: Course): boolean
  +registerStudent(student: Student): boolean
  +dropStudent(student: Student): boolean
  +isCourseAvailable(course: Course): boolean
  +addPrerequisite(course: Course, prerequisite: Course): boolean
  +getRegistarID(): String
  +getName(): String
  #getRegistarID(): String
  #getName(): String
}

Student -- Course: enrolls in
Advisor -- Student: advises
Registrar -- Course: manages

@enduml