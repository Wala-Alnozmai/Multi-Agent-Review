package acceptance;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Discovers the generated classes on the test classpath.
 *
 * The acceptance suite must not hard-code generated type names (see Probe), so
 * it needs the list at runtime. The package is supplied by the harness through
 * the system property {@code acceptance.package}, and class names are read from
 * the compiled output directory rather than the sources, so a class that failed
 * to compile is simply absent — which the invariant tests then report as a
 * failure with an explicit reason.
 */
public final class Generated {

    private Generated() {
    }

    public static String pkg() {
        String p = System.getProperty("acceptance.package");
        if (p == null || p.isBlank()) {
            throw new IllegalStateException(
                    "system property acceptance.package was not set by the harness");
        }
        return p;
    }

    /** Simple names of every compiled generated class. */
    public static List<String> classNames() {
        String pkg = pkg();
        Path root = Paths.get(System.getProperty("acceptance.classes", "target/classes"))
                .resolve(pkg.replace('.', '/'));
        if (!Files.isDirectory(root)) {
            return List.of();
        }
        try (var stream = Files.list(root)) {
            return stream
                    .map(p -> p.getFileName().toString())
                    .filter(n -> n.endsWith(".class"))
                    .map(n -> n.substring(0, n.length() - ".class".length()))
                    // skip nested/synthetic classes: their outer class is enough
                    .filter(n -> !n.contains("$"))
                    .sorted()
                    .collect(Collectors.toList());
        } catch (IOException e) {
            return List.of();
        }
    }

    public static Probe probe() {
        return new Probe(pkg(), classNames());
    }
}
