**UC1: Browse Course Catalog**

* Use Case ID: UC1
* Use Case Name: Browse Course Catalog
* Actors involved: Student
* Preconditions: The system is available, and the student has a valid university login.
* Postconditions: The student has viewed the course catalog for the upcoming term.
* Main Flow:
    1. The student logs in to the system using their university credentials.
    2. The system displays the course catalog for the upcoming term.
    3. The student browses the course catalog, viewing available courses and their details.
    4. The student can filter or sort the course catalog by various criteria (e.g., course name, instructor, department).
* Alternative Flows:
    3a: If the student encounters an error while browsing the course catalog, the system displays an error message and allows the student to retry or contact the registrar's office for assistance.
* System Operations:
    browseCourseCatalog(): void

**UC2: View Course Details**

* Use Case ID: UC2
* Use Case Name: View Course Details
* Actors involved: Student
* Preconditions: The student has logged in to the system and has viewed the course catalog.
* Postconditions: The student has viewed the details of a specific course.
* Main Flow:
    1. The student selects a course from the course catalog.
    2. The system displays the course details, including instructor, schedule, capacity, and prerequisites.
    3. The student can view additional information about the course, such as course description, learning objectives, and course materials.
* Alternative Flows:
    2a: If the student encounters an error while viewing course details, the system displays an error message and allows the student to retry or contact the registrar's office for assistance.
* System Operations:
    viewCourseDetails(courseId: String): void

**UC3: Register for Course**

* Use Case ID: UC3
* Use Case Name: Register for Course
* Actors involved: Student
* Preconditions: The student has logged in to the system and has viewed the course catalog.
* Postconditions: The student has successfully registered for a course.
* Main Flow:
    1. The student selects a course from the course catalog.
    2. The system checks if the student meets the course prerequisites and if the course is not full.
    3. The student confirms their registration for the course.
    4. The system updates the student's schedule and enrollment status.
* Alternative Flows:
    2a: If the student does not meet the course prerequisites, the system displays an error message and advises the student to take the required courses.
    2b: If the course is full, the system displays an error message and advises the student to try again later or consider alternative courses.
* System Operations:
    registerForCourse(courseId: String): void

... (rest of the use cases)