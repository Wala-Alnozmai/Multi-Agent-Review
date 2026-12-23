Here is the corrected artifact:

Domain Classes:
  - Student: studentId, courseId
  - Course: courseId, instructor, schedule, capacity, prerequisites
  - Advisor: advisorId, adviseeId
  - Registrar: registrarId

Associations:
  - Student enrolls in Course (1..*)
  - Advisor advises Student (1..*)
  - Registrar manages Course (1..*)
  - Course has prerequisites (0..*)

UML Domain Model (PlantUML):
@startuml
class Student
class Course
class Advisor
class Registrar

Student -- Course : enrolls in
Advisor -- Student : advises
Registrar -- Course : manages
Course -- Course : has prerequisites

@enduml