package ucras;

import org.junit.jupiter.api.*;

public class RegistrarTest {

    @BeforeEach
    void setUp() {
        // No setup required
    }

    @Test
    void testRegistrarConstructor() {
        String registrarID = "RegistrarID";
        Registrar registrar = new Registrar(registrarID);
        assertEquals(registrarID, registrar.getRegistrarID());
    }

    @Test
    void testManageCourse() {
        Registrar registrar = new Registrar("RegistrarID");
        Course course = new Course("CourseID", "Instructor", new Date(), 1);
        assertTrue(registrar.manageCourse(course));
    }

    @Test
    void testGetCourses() {
        Registrar registrar = new Registrar("RegistrarID");
        assertEquals(List.of(new Course("CourseID")), registrar.getCourses());
    }
}
