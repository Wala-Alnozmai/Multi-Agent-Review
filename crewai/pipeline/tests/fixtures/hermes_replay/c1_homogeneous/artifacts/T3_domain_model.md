Domain Classes:
  - Student: studentId, name, major
  - Course: courseId, name, credits, prerequisites, capacity
  - Advisor: advisorId, name
  - Registrar: registrarId, name

Associations:
  - Student enrolls in Course (1..*)
  - Advisor advises Student (1..*)
  - Registrar manages Course (1..*)

UML Domain Model (PlantUML):
@startuml
class Student
  studentId
  name
  major

class Course
  courseId
  name
  credits
  prerequisites
  capacity

class Advisor
  advisorId
  name

class Registrar
  registrarId
  name

Student -- Course : enrolls in
Advisor -- Student : advises
Registrar -- Course : manages

@enduml