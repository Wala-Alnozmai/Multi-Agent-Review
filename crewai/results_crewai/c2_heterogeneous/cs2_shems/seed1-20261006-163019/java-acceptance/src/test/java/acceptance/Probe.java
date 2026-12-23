package acceptance;

import java.lang.reflect.*;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Reflective probe over model-generated code.
 *
 * WHY REFLECTION: an acceptance suite that referenced generated classes directly
 * (`new Student(...)`) would fail to COMPILE whenever a model chose different
 * names, and a compile failure is indistinguishable from broken behaviour — the
 * suite would report zero tests run, which is exactly the defect this harness
 * exists to remove. Every lookup here is by name/shape at runtime, so the suite
 * always compiles and always runs; a missing capability becomes a FAILING test
 * with a readable reason rather than a build error.
 *
 * The probe is deliberately generous about naming (case-insensitive, substring,
 * common synonyms) so that a model is never penalised for vocabulary, only for
 * absent or incorrect behaviour.
 */
public final class Probe {

    private final String pkg;
    private final List<Class<?>> classes = new ArrayList<>();

    public Probe(String pkg, List<String> classNames) {
        this.pkg = pkg;
        for (String n : classNames) {
            try {
                classes.add(Class.forName(pkg + "." + n));
            } catch (Throwable ignored) {
                // a class listed by the scanner may fail to load; skip it
            }
        }
    }

    /** All loadable generated classes. */
    public List<Class<?>> classes() {
        return classes;
    }

    public boolean isEmpty() {
        return classes.isEmpty();
    }

    // ---------------------------------------------------------------- lookup

    /** First class whose simple name contains any of the given fragments. */
    public Optional<Class<?>> type(String... fragments) {
        for (String f : fragments) {
            for (Class<?> c : classes) {
                if (c.getSimpleName().toLowerCase().contains(f.toLowerCase())) {
                    return Optional.of(c);
                }
            }
        }
        return Optional.empty();
    }

    /** Every method on every class whose name contains any fragment. */
    public List<Method> methods(String... fragments) {
        List<Method> out = new ArrayList<>();
        for (Class<?> c : classes) {
            for (Method m : safeMethods(c)) {
                String n = m.getName().toLowerCase();
                for (String f : fragments) {
                    if (n.contains(f.toLowerCase())) {
                        out.add(m);
                        break;
                    }
                }
            }
        }
        return out;
    }

    /** Methods on one class whose name contains any fragment. */
    public List<Method> methodsOn(Class<?> c, String... fragments) {
        List<Method> out = new ArrayList<>();
        for (Method m : safeMethods(c)) {
            String n = m.getName().toLowerCase();
            for (String f : fragments) {
                if (n.contains(f.toLowerCase())) {
                    out.add(m);
                    break;
                }
            }
        }
        return out;
    }

    public List<Field> fields(String... fragments) {
        List<Field> out = new ArrayList<>();
        for (Class<?> c : classes) {
            for (Field fl : safeFields(c)) {
                String n = fl.getName().toLowerCase();
                for (String f : fragments) {
                    if (n.contains(f.toLowerCase())) {
                        out.add(fl);
                        break;
                    }
                }
            }
        }
        return out;
    }

    private Method[] safeMethods(Class<?> c) {
        try {
            return c.getDeclaredMethods();
        } catch (Throwable t) {
            return new Method[0];
        }
    }

    private Field[] safeFields(Class<?> c) {
        try {
            return c.getDeclaredFields();
        } catch (Throwable t) {
            return new Field[0];
        }
    }

    // ------------------------------------------------------- implementedness

    /**
     * True when the method body plausibly does something.
     *
     * A stub whose body is `{}` or `{ return null; }` cannot implement an
     * invariant. Bytecode length is the only body signal available reflectively;
     * abstract/native methods have none. This is a necessary-not-sufficient
     * check used to explain failures, never to pass a test on its own.
     */
    public boolean looksImplemented(Method m) {
        if (Modifier.isAbstract(m.getModifiers()) || Modifier.isNative(m.getModifiers())) {
            return false;
        }
        return true;   // body length is not reflectively visible; behaviour tests decide
    }

    // -------------------------------------------------------- instantiation

    /** Best-effort instance of a class, trying every constructor with synthesised args. */
    public Optional<Object> instantiate(Class<?> c) {
        Constructor<?>[] ctors;
        try {
            ctors = c.getDeclaredConstructors();
        } catch (Throwable t) {
            return Optional.empty();
        }
        // fewest parameters first: least chance of needing a meaningful value
        List<Constructor<?>> ordered = Arrays.stream(ctors)
                .sorted(Comparator.comparingInt(Constructor::getParameterCount))
                .collect(Collectors.toList());
        for (Constructor<?> ctor : ordered) {
            try {
                ctor.setAccessible(true);
                Object[] args = new Object[ctor.getParameterCount()];
                Class<?>[] types = ctor.getParameterTypes();
                for (int i = 0; i < args.length; i++) {
                    args[i] = sample(types[i]);
                }
                return Optional.of(ctor.newInstance(args));
            } catch (Throwable ignored) {
                // try the next constructor
            }
        }
        return Optional.empty();
    }

    /** A plausible value for a parameter type. */
    public Object sample(Class<?> t) {
        if (t == int.class || t == Integer.class) return 1;
        if (t == long.class || t == Long.class) return 1L;
        if (t == double.class || t == Double.class) return 1.0d;
        if (t == float.class || t == Float.class) return 1.0f;
        if (t == boolean.class || t == Boolean.class) return false;
        if (t == char.class || t == Character.class) return 'x';
        if (t == short.class || t == Short.class) return (short) 1;
        if (t == byte.class || t == Byte.class) return (byte) 1;
        if (t == String.class) return "test";
        if (t == List.class || t == Collection.class || t == Iterable.class) return new ArrayList<>();
        if (t == Map.class) return new HashMap<>();
        if (t == Set.class) return new HashSet<>();
        if (t.isArray()) return Array.newInstance(t.getComponentType(), 0);
        if (t.isEnum()) {
            Object[] cs = t.getEnumConstants();
            return cs != null && cs.length > 0 ? cs[0] : null;
        }
        if (t.isInterface() || Modifier.isAbstract(t.getModifiers())) return null;
        if (classes.contains(t)) return instantiate(t).orElse(null);
        try {
            Constructor<?> c = t.getDeclaredConstructor();
            c.setAccessible(true);
            return c.newInstance();
        } catch (Throwable t2) {
            return null;
        }
    }

    /** Invoke a method with synthesised arguments; Optional.empty() if it blew up. */
    public Optional<Object> call(Object target, Method m, Object... explicit) {
        try {
            m.setAccessible(true);
            Class<?>[] types = m.getParameterTypes();
            Object[] args = new Object[types.length];
            for (int i = 0; i < types.length; i++) {
                args[i] = i < explicit.length && explicit[i] != null ? explicit[i] : sample(types[i]);
            }
            Object owner = Modifier.isStatic(m.getModifiers()) ? null : target;
            return Optional.ofNullable(m.invoke(owner, args));
        } catch (Throwable t) {
            return Optional.empty();
        }
    }

    /** Did calling this method signal a refusal (false, null-with-boolean, or throw)? */
    public boolean refuses(Object target, Method m, Object... args) {
        try {
            m.setAccessible(true);
            Class<?>[] types = m.getParameterTypes();
            Object[] real = new Object[types.length];
            for (int i = 0; i < types.length; i++) {
                real[i] = i < args.length && args[i] != null ? args[i] : sample(types[i]);
            }
            Object owner = Modifier.isStatic(m.getModifiers()) ? null : target;
            Object r = m.invoke(owner, real);
            if (r instanceof Boolean) return !((Boolean) r);
            return false;                      // returned normally: no refusal signalled
        } catch (InvocationTargetException e) {
            return true;                       // threw from inside: an explicit refusal
        } catch (Throwable t) {
            return false;                      // could not invoke: not evidence of refusal
        }
    }

    /** Human-readable inventory, used in failure messages. */
    public String inventory() {
        if (classes.isEmpty()) return "(no loadable classes)";
        return classes.stream()
                .map(c -> c.getSimpleName() + "[" + safeMethods(c).length + " methods]")
                .collect(Collectors.joining(", "));
    }
}
