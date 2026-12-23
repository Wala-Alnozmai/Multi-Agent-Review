"""Turn generated Markdown into a compilable, testable Maven project.

T8 and T9 emit prose containing fenced ```java blocks. To measure correctness we
must actually compile and run that code, so this module extracts the blocks,
recovers a filename for each class, writes a minimal Maven project, and shells
out to javac / mvn test. Everything it reports is observed tool output — a
failed compile is recorded as a failed compile, never smoothed over.
"""

from __future__ import annotations

import dataclasses
import json
import pathlib
import re
import shutil
import subprocess

FENCE = re.compile(r"```(?:java|Java|JAVA)?\s*\n(.*?)```", re.S)
FILE_HINT = re.compile(r"//\s*File:\s*([A-Za-z_$][\w$]*)\.java", re.I)
TYPE_DECL = re.compile(
    r"^\s*(?:public\s+|final\s+|abstract\s+|sealed\s+|non-sealed\s+)*"
    r"(class|interface|enum|record)\s+([A-Za-z_$][\w$]*)",
    re.M,
)
PACKAGE_DECL = re.compile(r"^\s*package\s+[\w.]+\s*;", re.M)
IMPORT_DECL = re.compile(r"^\s*import\s+[\w.*]+\s*;", re.M)
PUBLIC_TYPE = re.compile(
    r"^\s*public\s+(?:final\s+|abstract\s+|sealed\s+|non-sealed\s+)*"
    r"(?:class|interface|enum|record)\s+([A-Za-z_$][\w$]*)",
    re.M,
)

JUNIT_MARKERS = ("@Test", "org.junit", "@BeforeEach", "@AfterEach")

POM = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>edu.oakland.maspipe</groupId>
  <artifactId>{artifact}</artifactId>
  <version>1.0.0</version>
  <packaging>jar</packaging>
  <properties>
    <maven.compiler.source>17</maven.compiler.source>
    <maven.compiler.target>17</maven.compiler.target>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <dependencies>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter</artifactId>
      <version>5.10.2</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
  <build>
    <plugins>
      <plugin>
        <groupId>org.apache.maven.plugins</groupId>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.2.5</version>
        <configuration>
          <testFailureIgnore>true</testFailureIgnore>
          <!-- The model's own tests and the fixed acceptance suite must never be
               conflated: they answer different questions (self-consistency vs
               ground-truth adequacy). Each runs in its own execution with its own
               report directory, so their counts stay separable. -->
          <excludes>
            <exclude>acceptance/**</exclude>
          </excludes>
          <reportsDirectory>${{project.build.directory}}/surefire-reports</reportsDirectory>
        </configuration>
        <executions>
          <execution>
            <id>acceptance</id>
            <phase>none</phase>
            <goals><goal>test</goal></goals>
            <configuration>
              <testFailureIgnore>true</testFailureIgnore>
              <excludes combine.self="override"/>
              <includes>
                <include>acceptance/**/*Test.java</include>
              </includes>
              <reportsDirectory>${{project.build.directory}}/acceptance-reports</reportsDirectory>
              <systemPropertyVariables>
                <acceptance.package>{artifact}</acceptance.package>
                <acceptance.classes>${{project.build.outputDirectory}}</acceptance.classes>
              </systemPropertyVariables>
            </configuration>
          </execution>
        </executions>
      </plugin>
    </plugins>
  </build>
</project>
"""


@dataclasses.dataclass
class JavaFile:
    filename: str
    source: str
    is_test: bool


@dataclasses.dataclass
class BuildReport:
    """What actually happened when the generated code met a real compiler."""

    main_files: list[str]
    test_files: list[str]
    compile_ok: bool
    compile_errors: int
    compile_log: str
    tests_ran: bool
    tests_total: int
    tests_failed: int
    tests_errors: int
    tests_skipped: int
    test_log: str
    # -- fixed, hand-written acceptance suite (independent of the model's tests) --
    # Kept in separate fields so the two are never summed: the model's own tests
    # measure self-consistency, these measure ground-truth adequacy.
    acceptance_ran: bool = False
    acceptance_total: int = 0
    acceptance_failed: int = 0
    acceptance_errors: int = 0
    acceptance_log: str = ""
    acceptance_failures: list[str] = dataclasses.field(default_factory=list)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


def _split_blocks(markdown: str) -> list[str]:
    blocks = [b.strip() for b in FENCE.findall(markdown or "")]
    blocks = [b for b in blocks if b]
    if blocks:
        return blocks
    # Some runs emit bare code with no fence at all; salvage it if it looks like Java.
    if markdown and TYPE_DECL.search(markdown):
        return [markdown.strip()]
    return []


def _split_multi_type(block: str) -> list[str]:
    """Split a block that declares several top-level types into one piece per type.

    Java requires one public type per file, but the models routinely emit a whole
    system inside a single fence. Two layouts occur in practice and both are
    handled here:

      1. explicit ``// File: X.java`` headers before each class — split on those;
      2. bare consecutive type declarations — split on the declarations, taking
         the shared header (package/import lines) only from the region *before*
         the first declaration.

    Splitting on the last header line in the whole block would discard almost
    every split point, because per-class ``package`` lines appear throughout.
    """
    hints = list(FILE_HINT.finditer(block))
    if len(hints) > 1:
        pieces: list[str] = []
        for i, hint in enumerate(hints):
            start = hint.start()
            end = hints[i + 1].start() if i + 1 < len(hints) else len(block)
            piece = block[start:end].strip()
            if piece and TYPE_DECL.search(piece):
                pieces.append(piece)
        if pieces:
            return pieces

    decls = list(TYPE_DECL.finditer(block))
    if len(decls) <= 1:
        return [block]

    first_decl = decls[0].start()
    header_parts = [
        m.group(0).strip()
        for m in list(PACKAGE_DECL.finditer(block)) + list(IMPORT_DECL.finditer(block))
        if m.start() < first_decl
    ]
    header = "\n".join(header_parts)

    pieces = []
    starts = [m.start() for m in decls]
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(block)
        body = block[start:end].strip()
        if not body:
            continue
        pieces.append(f"{header}\n\n{body}" if header else body)
    return pieces or [block]


def _name_for(source: str, index: int) -> str:
    hint = FILE_HINT.search(source)
    if hint:
        return hint.group(1)
    pub = PUBLIC_TYPE.search(source)
    if pub:
        return pub.group(1)
    decl = TYPE_DECL.search(source)
    if decl:
        return decl.group(2)
    return f"Generated{index}"


def _normalize(source: str, package: str) -> str:
    """Force a single package declaration and drop stray markdown residue."""
    source = source.strip()
    source = PACKAGE_DECL.sub("", source, count=1).strip()
    return f"package {package};\n\n{source}\n"


def extract_java(markdown: str, package: str, as_test: bool | None = None) -> list[JavaFile]:
    """Pull compilable Java files out of one generated artifact."""
    files: list[JavaFile] = []
    seen: set[str] = set()
    idx = 0
    for block in _split_blocks(markdown):
        for piece in _split_multi_type(block):
            if not TYPE_DECL.search(piece):
                continue
            idx += 1
            name = _name_for(piece, idx)
            is_test = (
                as_test
                if as_test is not None
                else (name.endswith("Test") or any(m in piece for m in JUNIT_MARKERS))
            )
            filename = f"{name}.java"
            if filename in seen:      # later duplicate wins: models often revise in place
                files = [f for f in files if f.filename != filename]
            seen.add(filename)
            files.append(JavaFile(filename, _normalize(piece, package), is_test))
    return files


def _count(pattern: str, text: str) -> int:
    return len(re.findall(pattern, text))


def build_and_test(
    impl_markdown: str,
    test_markdown: str,
    package: str,
    workdir: pathlib.Path,
    timeout: int = 900,
    acceptance_dir: pathlib.Path | None = None,
) -> BuildReport:
    """Write, compile, and test the generated code. Returns observed results.

    ``acceptance_dir`` points at a directory of hand-written, model-independent
    acceptance tests (``pipeline/acceptance/<case>/`` plus ``common/``). When
    supplied they are compiled alongside the model's tests but executed as a
    SEPARATE Maven execution, so ground-truth adequacy never gets mixed into the
    model's self-reported test counts.
    """
    workdir = pathlib.Path(workdir)
    if workdir.exists():
        shutil.rmtree(workdir)
    main_dir = workdir / "src" / "main" / "java" / package
    test_dir = workdir / "src" / "test" / "java" / package
    main_dir.mkdir(parents=True)
    test_dir.mkdir(parents=True)

    impl_files = extract_java(impl_markdown, package)
    test_files = extract_java(test_markdown, package, as_test=True)

    # T8 sometimes emits tests too; those belong on the test source path.
    main_names = set()
    for f in impl_files:
        target = test_dir if f.is_test else main_dir
        (target / f.filename).write_text(f.source)
        if not f.is_test:
            main_names.add(f.filename)
    for f in test_files:
        if f.filename in main_names:      # don't let T9 overwrite production code
            continue
        (test_dir / f.filename).write_text(f.source)

    (workdir / "pom.xml").write_text(POM.format(artifact=package))

    main_written = sorted(p.name for p in main_dir.glob("*.java"))
    test_written = sorted(p.name for p in test_dir.glob("*.java"))

    if not main_written:
        return BuildReport(
            main_files=[], test_files=test_written, compile_ok=False,
            compile_errors=0, compile_log="no Java source extracted from T8 artifact",
            tests_ran=False, tests_total=0, tests_failed=0, tests_errors=0,
            tests_skipped=0, test_log="",
        )

    mvn = shutil.which("mvn")
    if mvn is None:
        return BuildReport(
            main_files=main_written, test_files=test_written, compile_ok=False,
            compile_errors=0, compile_log="maven not installed; cannot build",
            tests_ran=False, tests_total=0, tests_failed=0, tests_errors=0,
            tests_skipped=0, test_log="",
        )

    def run(args: list[str]) -> subprocess.CompletedProcess:
        flags = ["-o"] if _primed() else ["-B"]
        return subprocess.run(
            [mvn, "-q", *flags, *args],
            cwd=workdir, capture_output=True, text=True, timeout=timeout,
        )

    try:
        compile_proc = run(["compile"])
    except subprocess.TimeoutExpired:
        return BuildReport(
            main_written, test_written, False, 0, "compile timed out",
            False, 0, 0, 0, 0, "",
        )
    compile_log = (compile_proc.stdout + compile_proc.stderr)[-20000:]
    compile_ok = compile_proc.returncode == 0
    compile_errors = _count(r"\[ERROR\].*\.java", compile_log)

    tests_ran = tests_total = tests_failed = tests_errors = tests_skipped = 0
    test_log = ""
    if compile_ok and test_written:
        try:
            test_proc = run(["test"])
            test_log = (test_proc.stdout + test_proc.stderr)[-20000:]
            tests_ran = True
            summary = _parse_surefire(workdir)
            tests_total = summary["total"]
            tests_failed = summary["failures"]
            tests_errors = summary["errors"]
            tests_skipped = summary["skipped"]
        except subprocess.TimeoutExpired:
            test_log = "test run timed out"
            tests_ran = False
    elif compile_ok:
        test_log = "no test sources extracted from T9 artifact"

    # ---- fixed acceptance suite ------------------------------------------------
    # Runs whenever the main sources compile, INDEPENDENTLY of whether the model
    # produced any tests of its own. This is what makes correctness measure
    # ground-truth adequacy rather than build health: empty-but-compiling code
    # compiles fine and then fails these tests.
    acc_ran = False
    acc_total = acc_failed = acc_errors = 0
    acc_log = ""
    acc_failures: list[str] = []
    if compile_ok and acceptance_dir is not None:
        # Run the acceptance suite in its OWN project containing the generated
        # MAIN sources and the acceptance tests only. Isolation is essential: the
        # model's own test sources frequently fail to compile (referencing methods
        # or classes it never generated), and in a shared project that failure
        # aborts test-compile before the acceptance suite can run — leaving the
        # behavioural term silently unmeasured, which is the exact hole this
        # suite exists to close.
        acc_work = workdir.parent / (workdir.name + "-acceptance")
        try:
            if acc_work.exists():
                shutil.rmtree(acc_work)
            acc_main = acc_work / "src" / "main" / "java" / package
            acc_test = acc_work / "src" / "test" / "java" / "acceptance"
            acc_main.mkdir(parents=True)
            acc_test.mkdir(parents=True)
            for src in main_dir.glob("*.java"):
                shutil.copy(src, acc_main / src.name)
            common = pathlib.Path(acceptance_dir).parent / "common"
            for src in list(common.glob("*.java")) + \
                    list(pathlib.Path(acceptance_dir).glob("*.java")):
                shutil.copy(src, acc_test / src.name)
            (acc_work / "pom.xml").write_text(POM.format(artifact=package))

            flags = ["-o"] if _primed() else ["-B"]
            acc_proc = subprocess.run(
                [mvn, "-q", *flags, "test-compile", "surefire:test@acceptance"],
                cwd=acc_work, capture_output=True, text=True, timeout=timeout,
            )
            acc_log = (acc_proc.stdout + acc_proc.stderr)[-20000:]
            summary = _parse_surefire(acc_work, "acceptance-reports")
            acc_total = summary["total"]
            acc_failed = summary["failures"]
            acc_errors = summary["errors"]
            acc_ran = acc_total > 0
            acc_failures = _acceptance_failures(acc_work)
            if not acc_ran:
                acc_log += "\n[harness] acceptance suite produced no test results"
        except subprocess.TimeoutExpired:
            acc_log = "acceptance run timed out"
        except Exception as exc:                       # never let this kill a run
            acc_log = f"acceptance harness error: {type(exc).__name__}: {exc}"
    elif acceptance_dir is not None:
        acc_log = "main sources did not compile; acceptance suite could not run"

    return BuildReport(
        main_files=main_written,
        test_files=test_written,
        compile_ok=compile_ok,
        compile_errors=compile_errors,
        compile_log=compile_log,
        tests_ran=bool(tests_ran),
        tests_total=tests_total,
        tests_failed=tests_failed,
        tests_errors=tests_errors,
        tests_skipped=tests_skipped,
        test_log=test_log,
        acceptance_ran=acc_ran,
        acceptance_total=acc_total,
        acceptance_failed=acc_failed,
        acceptance_errors=acc_errors,
        acceptance_log=acc_log,
        acceptance_failures=acc_failures,
    )


SENTINEL = pathlib.Path.home() / ".m2" / ".maspipe-primed"


def _primed() -> bool:
    """True once a full online build has cached every plugin we need.

    Maven is run offline after priming so that a network hiccup mid-experiment
    cannot turn a working build into a spurious 'does not compile' result.
    """
    return SENTINEL.exists()


def prime_maven(timeout: int = 900) -> tuple[bool, str]:
    """Download the compiler/surefire plugins and JUnit once, then set the sentinel."""
    mvn = shutil.which("mvn")
    if mvn is None:
        return False, "maven not installed"
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp) / "prime"
        src = work / "src" / "main" / "java" / "prime"
        test = work / "src" / "test" / "java" / "prime"
        src.mkdir(parents=True)
        test.mkdir(parents=True)
        (work / "pom.xml").write_text(POM.format(artifact="prime"))
        (src / "Ping.java").write_text(
            "package prime;\npublic class Ping { public int one() { return 1; } }\n"
        )
        (test / "PingTest.java").write_text(
            "package prime;\n"
            "import org.junit.jupiter.api.Test;\n"
            "import static org.junit.jupiter.api.Assertions.*;\n"
            "public class PingTest { @Test void one() { assertEquals(1, new Ping().one()); } }\n"
        )
        proc = subprocess.run(
            [mvn, "-q", "-B", "test"], cwd=work,
            capture_output=True, text=True, timeout=timeout,
        )
        log = (proc.stdout + proc.stderr)[-4000:]
        if proc.returncode == 0:
            SENTINEL.parent.mkdir(parents=True, exist_ok=True)
            SENTINEL.write_text("maven plugin cache primed for maspipe\n")
            return True, log
        return False, log


def _parse_surefire(workdir: pathlib.Path, subdir: str = "surefire-reports") -> dict[str, int]:
    """Read Surefire XML rather than scraping console text."""
    import xml.etree.ElementTree as ET

    totals = {"total": 0, "failures": 0, "errors": 0, "skipped": 0}
    reports = workdir / "target" / subdir
    if not reports.is_dir():
        return totals
    for xml in reports.glob("TEST-*.xml"):
        try:
            root = ET.parse(xml).getroot()
        except ET.ParseError:
            continue
        totals["total"] += int(root.get("tests", 0))
        totals["failures"] += int(root.get("failures", 0))
        totals["errors"] += int(root.get("errors", 0))
        totals["skipped"] += int(root.get("skipped", 0))
    return totals


def _acceptance_failures(workdir: pathlib.Path) -> list[str]:
    """Per-test verdicts from the acceptance run, as 'NAME: reason' strings.

    The reason text matters more than the count: it names the specific missing
    capability (\"no waitlist concept anywhere in the system\"), which is the
    evidence a reader needs to accept a correctness score.
    """
    import xml.etree.ElementTree as ET

    out: list[str] = []
    reports = workdir / "target" / "acceptance-reports"
    if not reports.is_dir():
        return out
    for xml in sorted(reports.glob("TEST-*.xml")):
        try:
            root = ET.parse(xml).getroot()
        except ET.ParseError:
            continue
        for case in root.iter("testcase"):
            name = case.get("name", "?")
            bad = None
            for tag in ("failure", "error"):
                node = case.find(tag)
                if node is not None:
                    bad = (node.get("message") or node.text or tag).strip()
                    break
            if bad:
                out.append(f"{name}: {bad.splitlines()[0][:220]}")
    return out


def write_report(report: BuildReport, path: pathlib.Path) -> None:
    path.write_text(json.dumps(report.to_dict(), indent=2))
