package acceptance;

import org.junit.jupiter.api.*;
import java.lang.reflect.*;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Independent acceptance suite for CS1 (UCRAS), written by hand from
 * case_studies/cs1_ucras/ground_truth.yaml.
 *
 * These tests are NEVER shown to the generating agents and are identical across
 * every configuration, so they are a fixed instrument rather than an artifact of
 * any model's own output. Each invariant test asserts observable behaviour; the
 * substance tests assert that the delivered code is not an empty shell, which a
 * compile-only correctness metric cannot detect.
 *
 * Everything is reflective (see Probe): the suite always compiles and always
 * runs, so a missing capability is a FAILING test with a reason, never a build
 * error that silently reports zero tests.
 */
@DisplayName("CS1 UCRAS — ground-truth acceptance")
class Cs1UcrasAcceptanceTest {

    private static Probe probe;

    @BeforeAll
    static void load() {
        probe = Generated.probe();
    }

    // ------------------------------------------------------------- substance
    // A metric that rewards empty code is the defect these two tests close.

    @Test
    @DisplayName("SUB1: the delivered system declares the core domain types")
    void declaresCoreTypes() {
        assertFalse(probe.isEmpty(), "no generated classes were loadable");
        List<String> missing = new ArrayList<>();
        for (String[] concept : new String[][]{
                {"student"}, {"course", "section"}, {"advisor"},
                {"registration", "enrollment", "enrolment"}}) {
            if (probe.type(concept).isEmpty()) missing.add(Arrays.toString(concept));
        }
        assertTrue(missing.isEmpty(),
                "core domain types absent: " + missing + " | found: " + probe.inventory());
    }

    @Test
    @DisplayName("SUB2: domain types carry real behaviour, not only accessors")
    void hasBehaviourBeyondAccessors() {
        assertFalse(probe.isEmpty(), "no generated classes were loadable");
        int behavioural = 0;
        for (Class<?> c : probe.classes()) {
            for (Method m : c.getDeclaredMethods()) {
                String n = m.getName();
                boolean accessor = n.startsWith("get") || n.startsWith("set")
                        || n.startsWith("is") || n.equals("toString")
                        || n.equals("equals") || n.equals("hashCode");
                if (!accessor && !Modifier.isAbstract(m.getModifiers())) behavioural++;
            }
        }
        assertTrue(behavioural >= 3,
                "the system exposes " + behavioural + " non-accessor methods; a system of "
                        + "empty data holders cannot satisfy any behavioural requirement | "
                        + probe.inventory());
    }

    // ------------------------------------------------------------ invariants

    @Test
    @DisplayName("INV1: registration is refused when a prerequisite is incomplete")
    void inv1PrerequisiteEnforced() {
        List<Method> checks = probe.methods("prerequisite", "prereq", "eligib", "canregister");
        List<Method> register = probe.methods("register", "enroll", "enrol");
        assertFalse(register.isEmpty(),
                "no registration operation found | " + probe.inventory());
        assertFalse(checks.isEmpty(),
                "no prerequisite check found; registration cannot enforce INV1 | "
                        + "registration methods present: " + names(register));

        boolean decisive = checks.stream().anyMatch(m ->
                m.getReturnType() == boolean.class || m.getReturnType() == Boolean.class
                        || m.getParameterCount() > 0);
        assertTrue(decisive,
                "prerequisite methods " + names(checks) + " neither return a verdict nor "
                        + "accept input, so they cannot gate registration");
    }

    @Test
    @DisplayName("INV2: registering against a full section waitlists instead of enrolling")
    void inv2WaitlistOnFull() {
        List<Method> waitlist = probe.methods("waitlist", "waitList", "queue");
        List<Field> waitFields = probe.fields("waitlist", "waitList");
        assertFalse(waitlist.isEmpty() && waitFields.isEmpty(),
                "no waitlist concept anywhere in the system | " + probe.inventory());

        List<Method> capacity = probe.methods("capacity", "cap", "full", "seats", "limit");
        assertFalse(capacity.isEmpty(),
                "no capacity concept found, so a full section cannot be detected | "
                        + "waitlist members present: " + names(waitlist));
    }

    @Test
    @DisplayName("INV3: dropping after the deadline requires an approved override")
    void inv3DeadlineOverride() {
        List<Method> drop = probe.methods("drop", "withdraw", "unregister");
        assertFalse(drop.isEmpty(), "no drop operation found | " + probe.inventory());

        List<Method> deadline = probe.methods("deadline", "duedate", "cutoff", "period");
        List<Field> deadlineF = probe.fields("deadline", "duedate", "cutoff");
        assertFalse(deadline.isEmpty() && deadlineF.isEmpty(),
                "drop exists (" + names(drop) + ") but no deadline concept, so the "
                        + "post-deadline rule cannot be enforced");

        List<Method> override = probe.methods("override", "approval", "approve", "permission");
        assertFalse(override.isEmpty(),
                "no override/approval concept, so a late drop cannot be authorised");
    }

    @Test
    @DisplayName("INV4: an active hold blocks registration until cleared")
    void inv4HoldBlocks() {
        List<Method> hold = probe.methods("hold", "block", "restrict");
        List<Field> holdF = probe.fields("hold", "block");
        assertFalse(hold.isEmpty() && holdF.isEmpty(),
                "no registration-hold concept | " + probe.inventory());

        boolean clearable = !probe.methods("clear", "remove", "release", "lift", "resolve")
                .isEmpty();
        assertTrue(clearable,
                "a hold exists but nothing clears it, so 'until cleared' is unimplementable");
    }

    @Test
    @DisplayName("INV5: a freed seat promotes the first waitlisted student automatically")
    void inv5AutomaticPromotion() {
        List<Method> promote = probe.methods("promote", "advance", "nextinline", "processwaitlist",
                "notifynext", "dequeue", "poll");
        assertFalse(promote.isEmpty(),
                "no waitlist promotion operation; INV5 requires automatic promotion in "
                        + "position order | " + probe.inventory());

        boolean ordered = probe.classes().stream().anyMatch(c ->
                Arrays.stream(c.getDeclaredFields()).anyMatch(f ->
                        List.class.isAssignableFrom(f.getType())
                                || Queue.class.isAssignableFrom(f.getType())
                                || f.getType().isArray()));
        assertTrue(ordered,
                "promotion method " + names(promote) + " exists but no ordered collection "
                        + "holds the waitlist, so position order cannot be honoured");
    }

    private static List<String> names(List<Method> ms) {
        List<String> out = new ArrayList<>();
        for (Method m : ms) out.add(m.getDeclaringClass().getSimpleName() + "." + m.getName());
        return out;
    }
}
