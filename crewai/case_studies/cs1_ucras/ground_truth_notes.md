# CS1 (UCRAS) — Ground-Truth Notes for Grading

Reference anchor for the validity metric (syntactic + semantic checks per task).
Not passed to the agents; used by the evaluator (and controller's ledger in
Config 3) to judge completeness/consistency/correctness of generated artifacts.

## Expected actors
- Student
- Faculty Advisor
- Registrar (office staff)

## Expected core domain concepts (T4 classes)
- Student (id, name, advisorId, gpa, holds[])
- Course (code, title, credits, prerequisites[])
- Section (courseCode, term, capacity, enrolledCount, schedule)
- Enrollment (studentId, sectionId, status: registered|waitlisted|dropped)
- Waitlist (sectionId, studentId, position)
- Advisor (facultyId, adviseeIds[])
- Hold (studentId, type, reason, placedBy, timestamp)
- OverrideRequest (id, studentId, type, rationale, status: pending|approved|denied, decidedBy)

## Expected system operations (T5, derived from user-initiated actions)
- browseCatalog(term: String): List<Course>
- registerForCourse(studentId: String, sectionId: String): boolean
- joinWaitlist(studentId: String, sectionId: String): boolean
- dropCourse(studentId: String, sectionId: String): boolean
- submitOverride(studentId: String, type: String, rationale: String): String
- decideOverride(overrideId: String, decision: String): boolean
- placeHold(studentId: String, type: String, reason: String): boolean
- viewAdvisees(advisorId: String): List<Student>
- publishTermCalendar(term: String, dates: Map): boolean

## Key behavioral invariants (for T8/T9 semantic validity)
- A student cannot register for a course if any prerequisite is incomplete.
- Registration against a full section places the student on the waitlist.
- Dropping after the deadline requires an approved override.
- A registration hold blocks all registration actions until cleared.
- Waitlist promotion happens automatically in position order when a seat frees.

## Notes on alignment with baseline findings
- Early text-centric tasks (T1, T3, T5) should be high even non-interactively
  (parallel to TORS/T1=1.0, T5=1.0 in the reference paper).
- Modeling (T6, T7) and implementation (T8) are the expected weak points where
  interactive / heterogeneous configurations should show gains.
