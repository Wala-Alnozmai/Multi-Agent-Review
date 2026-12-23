package acceptance;

import org.junit.jupiter.api.*;
import java.lang.reflect.*;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Independent acceptance suite for CS4 (CKMS), written by hand from
 * case_studies/cs4_ckms/ground_truth.yaml.
 *
 * Uses reflection (via Probe) so the suite always compiles and always runs
 * regardless of what names the model chose. A missing capability is a failing
 * test with a reason, not a build error that silently reports zero tests.
 */
@DisplayName("CS4 CKMS — ground-truth acceptance")
class Cs4CkmsAcceptanceTest {

    private static Probe probe;

    @BeforeAll
    static void load() {
        probe = Generated.probe();
    }

    // ------------------------------------------------------------ substance

    @Test
    @DisplayName("SUB1: the delivered system declares the core domain types")
    void declaresCoreTypes() {
        assertFalse(probe.isEmpty(), "no generated classes were loadable");
        List<String> missing = new ArrayList<>();
        for (String[] concept : new String[][]{
                {"key", "cryptographic", "crypto"},
                {"developer", "dev"},
                {"vault", "partition", "store"},
                {"request", "keyrequest"}}) {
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

    // ----------------------------------------------------------- invariants

    @Test
    @DisplayName("INV1: suspended developers cannot request, access, or rotate keys")
    void inv1SuspendedDeveloperRejected() {
        List<Method> keyOps = probe.methods(
                "request", "access", "rotate", "revoke", "generate", "getkey", "usekey");
        assertFalse(keyOps.isEmpty(),
                "no key operation found; INV1 requires at least one key operation | "
                        + probe.inventory());

        boolean suspensionConcept =
                !probe.fields("suspended", "status", "active", "blocked", "accessStatus").isEmpty()
                || !probe.methods("suspend", "issuspended", "isactive", "isblocked").isEmpty();
        assertTrue(suspensionConcept,
                "key operations exist (" + names(keyOps) + ") but no developer "
                        + "suspension/status concept; suspended developers cannot be rejected");
    }

    @Test
    @DisplayName("INV2: expired or revoked keys cannot be accessed")
    void inv2ExpiredRevokedKeyRejected() {
        List<Method> access = probe.methods("access", "getkey", "retrieve", "use", "fetch");
        assertFalse(access.isEmpty(),
                "no key-access operation | " + probe.inventory());

        boolean expiry = !probe.fields("expir", "expire", "expiresAt", "expirationDate",
                "validUntil", "revoked", "status").isEmpty()
                || !probe.methods("isexpired", "isrevoked", "isvalid", "checkexpiry").isEmpty();
        assertTrue(expiry,
                "key access exists (" + names(access) + ") but no expiration or revocation "
                        + "concept; expired/revoked keys cannot be blocked");
    }

    @Test
    @DisplayName("INV3: production keys use scoped tokens, not plaintext export")
    void inv3ScopedTokenAccess() {
        boolean tokenConcept =
                !probe.fields("token", "scope", "accessToken", "vaultToken").isEmpty()
                || probe.type("token", "accesstoken", "vaulttoken").isPresent()
                || !probe.methods("token", "scope", "gettoken", "createtoken").isEmpty();
        assertTrue(tokenConcept,
                "no scoped-token concept found; INV3 requires vault-API access via "
                        + "scoped tokens | " + probe.inventory());
    }

    @Test
    @DisplayName("INV4: key rotation creates a new version and invalidates the old one")
    void inv4RotationInvalidatesOld() {
        List<Method> rotate = probe.methods("rotate", "renew", "refresh", "requestrotation");
        assertFalse(rotate.isEmpty(),
                "no rotation operation | " + probe.inventory());

        boolean versioning = !probe.fields("version", "previous", "old", "new", "replaced",
                "rotated", "status").isEmpty()
                || !probe.methods("invalidate", "revoke", "replace", "version").isEmpty();
        assertTrue(versioning,
                "rotation exists (" + names(rotate) + ") but no versioning or "
                        + "invalidation concept; atomicity of rotation cannot be enforced");
    }

    @Test
    @DisplayName("INV5: every key operation produces an audit log entry")
    void inv5AuditLogForEveryOperation() {
        boolean auditType = probe.type("auditlog", "audit", "log", "logentry").isPresent();
        boolean auditField = !probe.fields("auditlog", "audit", "log", "history").isEmpty();
        boolean auditMethod = !probe.methods("log", "audit", "record", "addentry",
                "logoperation").isEmpty();
        assertTrue(auditType || auditField || auditMethod,
                "no audit-log concept (type, field, or method) found; INV5 requires every "
                        + "key operation to produce a log entry | " + probe.inventory());
    }

    private static List<String> names(List<Method> ms) {
        List<String> out = new ArrayList<>();
        for (Method m : ms) out.add(m.getDeclaringClass().getSimpleName() + "." + m.getName());
        return out;
    }
}
