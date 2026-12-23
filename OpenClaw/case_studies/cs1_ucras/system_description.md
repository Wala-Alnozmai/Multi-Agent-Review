# CS1: University Course Registration & Advising System (UCRAS)

## System Description (input to T1)

The University Course Registration and Advising System (UCRAS) supports students,
faculty advisors, and the registrar's office at a university. Students use the
system to browse the course catalog for the upcoming term, view course details
(instructor, schedule, capacity, prerequisites), and register for courses
online. The system enforces prerequisites automatically: a student cannot
register for a course whose prerequisite courses have not been completed with a
passing grade. Enrollment caps are enforced in real time; when a course reaches
capacity, students may join a waitlist and are promoted automatically in order
of waitlist position if a seat opens.

Students can drop a course within the published drop deadline without penalty.
After the deadline, dropping requires advisor approval, submitted through the
system. Each student is assigned a faculty advisor; advisors can view their
advisees' transcripts, planned schedules, and registration holds, and can
approve or deny override requests (e.g., prerequisite waivers, over-capacity
enrollment, late drops). The system notifies students of advisor decisions by
e-mail.

The registrar's office manages the master course catalog: adding, updating,
and deactivating courses, setting enrollment caps, and publishing term calendars
including registration windows and drop deadlines. The registrar can place
registration holds on student accounts (e.g., unpaid tuition); a hold blocks
registration until resolved. For security, faculty and registrar staff must
authenticate with university credentials; students authenticate through the
university single sign-on service. The system logs all override decisions and
hold changes for audit purposes. At the end of each term, the system archives
enrollment records and generates utilization reports (seat fill rate per
course, waitlist length distribution) for department planning.

## Why this domain

- **Traditional, structured workflows** — mirrors TORS's spectrum role:
  well-defined entities (Student, Course, Section, Advisor, Hold, Waitlist),
  clear CRUD + state-transition behavior, credential-protected staff access.
  Expected to be the "familiar domain" where early text-centric tasks (T1,
  T3, T5) should score high even non-interactively — enabling direct
  comparison against TORS's reported pattern (T1/T5 = 1.0 non-interactively).
- No overlap with TORS, SWS, or FODS subject matter.
