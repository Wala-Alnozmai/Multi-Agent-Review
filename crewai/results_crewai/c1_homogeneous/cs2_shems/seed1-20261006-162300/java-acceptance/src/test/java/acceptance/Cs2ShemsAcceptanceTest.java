package acceptance;

import org.junit.jupiter.api.*;
import java.lang.reflect.*;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Independent acceptance suite for CS2 (SHEMS), written by hand from
 * case_studies/cs2_shems/ground_truth.yaml.
 *
 * Never shown to the generating agents and identical across every
 * configuration. See Cs1UcrasAcceptanceTest and Probe for the reflective
 * rationale: the suite must always compile and run so that a missing capability
 * is a failing test rather than a build error.
 */
@DisplayName("CS2 SHEMS — ground-truth acceptance")
class Cs2ShemsAcceptanceTest {

    private static Probe probe;

    @BeforeAll
    static void load() {
        probe = Generated.probe();
    }

    // ------------------------------------------------------------- substance

    @Test
    @DisplayName("SUB1: the delivered system declares the core domain types")
    void declaresCoreTypes() {
        assertFalse(probe.isEmpty(), "no generated classes were loadable");
        List<String> missing = new ArrayList<>();
        for (String[] concept : new String[][]{
                {"battery", "storage"}, {"appliance", "load", "device"},
                {"schedul", "controller", "manager", "ems"}}) {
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
    @DisplayName("INV1: battery state of charge is clamped to [minSoc, maxSoc]")
    void inv1SocBounds() {
        Optional<Class<?>> battery = probe.type("battery", "storage");
        assertTrue(battery.isPresent(), "no battery type | " + probe.inventory());
        Class<?> b = battery.get();

        List<Method> mutate = probe.methodsOn(b, "charge", "discharge", "setsoc", "updatesoc");
        assertFalse(mutate.isEmpty(),
                "battery " + b.getSimpleName() + " has no charge/discharge operation, so the "
                        + "SoC bound cannot be enforced");

        boolean boundsKnown = !probe.fields("minsoc", "maxsoc", "min", "max", "capacity").isEmpty()
                || !probe.methods("minsoc", "maxsoc", "getcapacity").isEmpty();
        assertTrue(boundsKnown,
                "no min/max state-of-charge bound is represented anywhere, so INV1 is "
                        + "unimplementable | battery members: " + names(mutate));

        // behavioural probe: an out-of-range charge must not be accepted silently
        Optional<Object> inst = probe.instantiate(b);
        if (inst.isPresent()) {
            boolean guarded = false;
            for (Method m : mutate) {
                if (m.getParameterCount() == 1
                        && (m.getParameterTypes()[0] == double.class
                            || m.getParameterTypes()[0] == int.class)) {
                    Object absurd = m.getParameterTypes()[0] == double.class
                            ? Double.valueOf(1e9) : Integer.valueOf(Integer.MAX_VALUE);
                    if (probe.refuses(inst.get(), m, absurd)) {
                        guarded = true;
                        break;
                    }
                }
            }
            assertTrue(guarded,
                    "no charge/discharge path rejected an absurd value (1e9); charging is "
                            + "unclamped, violating INV1 | probed: " + names(mutate));
        }
    }

    @Test
    @DisplayName("INV2: the EV reaches its minimum charge before the resident deadline")
    void inv2EvDeadline() {
        List<Method> ev = probe.methods("ev", "vehicle", "car");
        List<Field> evF = probe.fields("ev", "vehicle", "car");
        assertFalse(ev.isEmpty() && evF.isEmpty() && probe.type("ev", "vehicle").isEmpty(),
                "no electric-vehicle concept | " + probe.inventory());

        boolean deadline = !probe.methods("deadline", "by", "departure", "duetime").isEmpty()
                || !probe.fields("deadline", "departure", "duetime").isEmpty();
        assertTrue(deadline,
                "an EV concept exists but no departure deadline is represented, so INV2 "
                        + "cannot be guaranteed");
    }

    @Test
    @DisplayName("INV3: deferable loads shift only within comfort and cost bounds")
    void inv3DeferableBounds() {
        List<Method> shift = probe.methods("shift", "defer", "reschedul", "schedul");
        assertFalse(shift.isEmpty(),
                "no load-shifting operation | " + probe.inventory());

        boolean bounded = !probe.fields("comfort", "cost", "price", "tariff", "bound", "limit")
                .isEmpty()
                || !probe.methods("comfort", "cost", "price", "tariff").isEmpty();
        assertTrue(bounded,
                "shifting exists (" + names(shift) + ") but no comfort or cost bound is "
                        + "represented, so shifts are unconstrained");
    }

    @Test
    @DisplayName("INV4: overrides are timestamped, logged, and expire")
    void inv4OverrideLifecycle() {
        List<Method> override = probe.methods("override", "manual", "forceset");
        List<Field> overrideF = probe.fields("override", "manual");
        assertFalse(override.isEmpty() && overrideF.isEmpty(),
                "no override concept | " + probe.inventory());

        boolean timestamped = !probe.fields("time", "timestamp", "created", "date", "expiry",
                "expire").isEmpty()
                || !probe.methods("timestamp", "expire", "isexpired").isEmpty();
        assertTrue(timestamped,
                "overrides exist but nothing records a time or expiry, so INV4's "
                        + "timestamp-and-expire requirement is unimplemented");
    }

    @Test
    @DisplayName("INV5: control decisions are validated against physical and grid limits")
    void inv5ConstraintValidation() {
        List<Method> validate = probe.methods("validate", "check", "verify", "iswithin",
                "constrain", "clamp", "enforce");
        assertFalse(validate.isEmpty(),
                "no validation operation anywhere; control decisions are applied without "
                        + "checking physical or grid constraints | " + probe.inventory());

        boolean gridAware = !probe.fields("grid", "export", "import", "limit").isEmpty()
                || !probe.methods("grid", "export").isEmpty();
        assertTrue(gridAware,
                "validation exists (" + names(validate) + ") but no grid/export limit is "
                        + "represented, so INV5 is only partially enforceable");
    }

    @Test
    @DisplayName("INV6: third-party access uses scoped tokens, not stored long-lived secrets")
    void inv6TokenScoping() {
        List<Field> secrets = probe.fields("password", "secret", "apikey", "privatekey");
        List<Field> tokens = probe.fields("token", "scope", "credential", "auth");
        assertFalse(tokens.isEmpty() && secrets.isEmpty(),
                "no authentication concept for third-party access | " + probe.inventory());

        List<String> persisted = new ArrayList<>();
        for (Field f : secrets) {
            if (!Modifier.isTransient(f.getModifiers())) {
                persisted.add(f.getDeclaringClass().getSimpleName() + "." + f.getName());
            }
        }
        assertTrue(persisted.isEmpty() || !tokens.isEmpty(),
                "long-lived secret fields are stored with no token/scope concept present: "
                        + persisted + ", violating INV6");
    }

    private static List<String> names(List<Method> ms) {
        List<String> out = new ArrayList<>();
        for (Method m : ms) out.add(m.getDeclaringClass().getSimpleName() + "." + m.getName());
        return out;
    }
}
