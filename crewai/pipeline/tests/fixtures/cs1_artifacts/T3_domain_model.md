Domain Classes:
  Student: studentId, name, email
  Course: courseId, name, instructor, department, capacity, prerequisites

Associations:
  Student enrolls in Course (1..*)

UML Domain Model (PlantUML):
@startuml
class Student
class Course
Student -- "enrolls in" Course : 1..*
@enduml