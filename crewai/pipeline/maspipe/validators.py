"""Output validators, ported from the baseline repository.

The baseline gates each producer output behind a shape check before it is sent
to the reviewer; a failing output is regenerated (up to M retries) rather than
reviewed. These predicates reproduce that gate task by task so that C1 is a
faithful replication, then C2/C3 inherit the identical gate.
"""

from __future__ import annotations

MIN_LENGTH = 50


def strip_thought_block(output: str | None) -> str:
    """Drop trailing ReAct commentary ('Thought: ...') from an agent output."""
    if not output:
        return ""
    import re
    # Only explicit reasoning markup outside fenced code is commentary.
    parts = re.split(r'(```.*?```|~~~.*?~~~)', output, flags=re.S)
    kept = []
    for index, part in enumerate(parts):
        if index % 2:
            kept.append(part)
            continue
        part = re.sub(r'(?is)<think>.*?</think>', '', part)
        marker = re.search(r'(?im)^Thought:\s', part)
        if marker:
            kept.append(part[:marker.start()])
            break
        kept.append(part)
    return ''.join(kept).strip()


def _body(output: str | None) -> str | None:
    main = strip_thought_block(output)
    if not main or len(main) < MIN_LENGTH:
        return None
    return main


def valid_requirements(output: str | None) -> bool:
    main = _body(output)
    if main is None:
        return False
    return (
        "FR" in main
        or "NFR" in main
        or "Functional Requirements" in main
        or "Non-Functional Requirements" in main
    )


def _has_any(main: str, markers: list[str]) -> bool:
    return any(marker in main for marker in markers)


_USE_CASE_MARKERS = [
    "@startuml", "```plantuml", "```uml", "```mermaid",
    "+------", "|", "usecase", "actor ", "<</",
]

_DOMAIN_MARKERS = [
    "@startuml", "```plantuml", "```uml", "```mermaid",
    "classDiagram", "+------", "|", "class ", "association",
]

_SEQUENCE_MARKERS = [
    "@startuml", "```plantuml", "```uml", "```mermaid",
    "sequenceDiagram", "participant ", "+------", "|",
    "->", "-->", ": ", "alt ", "activate ", "deactivate ",
]

_CLASS_DIAGRAM_MARKERS = [
    "@startuml", "```plantuml", "```uml", "```mermaid",
    "classDiagram", "class ", "+------", "|", "--", "<|--", ": ", "compartment",
]

_SPEC_SECTIONS = [
    "Use Case ID", "Use Case Name", "Primary Actor",
    "Preconditions", "Postconditions", "Main Flow", "Alternative Flows",
]


def valid_use_case_model(output: str | None) -> bool:
    main = _body(output)
    return main is not None and _has_any(main, _USE_CASE_MARKERS)


def valid_use_case_spec(output: str | None) -> bool:
    main = _body(output)
    return main is not None and _has_any(main, _SPEC_SECTIONS)


def valid_domain_model(output: str | None) -> bool:
    main = _body(output)
    return main is not None and _has_any(main, _DOMAIN_MARKERS)


def valid_system_operations(output: str | None) -> bool:
    main = _body(output)
    if main is None:
        return False
    return ":" in main and ")" in main and "operation" in main.lower()


def valid_sequence_diagram(output: str | None) -> bool:
    main = _body(output)
    return main is not None and _has_any(main, _SEQUENCE_MARKERS)


def valid_design_class_diagram(output: str | None) -> bool:
    main = _body(output)
    return main is not None and _has_any(main, _CLASS_DIAGRAM_MARKERS)


def valid_implementation(output: str | None) -> bool:
    main = _body(output)
    if main is None:
        return False
    import re
    from .javabuild import extract_java
    # Prefer Java/unlabelled fences. Never salvage prose outside other fences.
    fences = re.findall(r'```([^\n`]*)\n(.*?)```', main, re.S)
    blocks = [body for language, body in fences if language.strip().lower() in ('java', '')]
    if not fences:
        blocks = [main]
    mask = re.compile(r'""".*?"""|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*.*?\*/', re.S)
    declaration = re.compile(
        r'(?m)^\s*(?:(?:public|protected|private|abstract|final|static|sealed|non-sealed)\s+)*'
        r'(?:class|interface|enum|record)\s+[A-Za-z_$][\w$]*'
        r'(?:\s*<[^{};]+>)?(?:\s*\([^{};]*\))?'
        r'(?:\s+(?:extends|implements|permits)\s+[\w$.,<>?\s]+)?\s*\{'
    )
    for block in blocks:
        code = mask.sub(lambda m: re.sub(r'[^\n]', ' ', m.group()), block)
        # Require an actual declaration header and a closed body, not a mention.
        for match in declaration.finditer(code):
            depth = 1
            for char in code[match.end():]:
                depth += (char == '{') - (char == '}')
                if depth == 0:
                    if extract_java('```java\n' + block + '\n```', 'app'):
                        return True
                    break
    return False


def valid_test_suite(output: str | None) -> bool:
    main = _body(output)
    if main is None:
        return False
    import re
    from .javabuild import extract_java
    # Lexical structural gate only: compiler and fixed acceptance remain evaluator.
    # Mask comments and literals before examining declarations/annotations.
    mask = re.compile(r'""".*?"""|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*.*?\*/', re.S)
    for file in extract_java(main, 'app', as_test=True):
        code = mask.sub(lambda m: ' ' * len(m.group()), file.source)
        imported = bool(re.search(r'\bimport\s+org\.junit\.jupiter\.api\.(?:Test|\*)\s*;', code))
        for cls in re.finditer(r'\bclass\s+[A-Za-z_$][\w$]*(?:\s+[^{};]+)?\s*\{', code):
            start = cls.end(); depth = 1; end = start
            while end < len(code) and depth:
                depth += (code[end] == '{') - (code[end] == '}')
                end += 1
            if depth:
                continue
            body = code[start:end-1]
            for method in re.finditer(r'@(org\.junit\.jupiter\.api\.)?Test\b\s*(?:\(\s*\))?\s*(?:(?:public|protected|private|final|static)\s+)*void\s+[A-Za-z_$][\w$]*\s*\([^{};]*\)\s*(?:throws\s+[\w.,\s]+)?\{', body):
                if method.group(1) or imported:
                    return True
    return False


VALIDATORS = {
    # Nine-task lifecycle (C1 / C2 / C3)
    "T1": valid_requirements,
    "T2": valid_use_case_model,
    "T3": valid_use_case_spec,
    "T4": valid_domain_model,
    "T5": valid_system_operations,
    "T6": valid_sequence_diagram,
    "T7": valid_design_class_diagram,
    "T8": valid_implementation,
    "T9": valid_test_suite,
    # Six-task lifecycle (C4 and new experiment configs)
    "six_T1": valid_use_case_model,       # T1 = Use Case Modeling
    "six_T2": valid_use_case_spec,        # T2 = Use Case Specification
    "six_T3": valid_domain_model,         # T3 = Domain Modeling
    "six_T4": valid_sequence_diagram,     # T4 = Design Modeling (has seq diagrams)
    "six_T5": valid_implementation,       # T5 = Java Implementation
    "six_T6": valid_test_suite,           # T6 = JUnit 5 Testing
}
