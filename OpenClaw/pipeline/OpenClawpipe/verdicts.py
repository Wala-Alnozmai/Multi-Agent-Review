"""Deterministic producer/reviewer verdict grammar; not a semantic truth check."""
import re
from .validators import strip_thought_block

_REJECTION = re.compile(r'^REJECTED(?:[ \t]*:[ \t]*[^\n]*|[ \t]*)$', re.I)

def reviewer_approved(output):
    text = strip_thought_block(output)
    lines = text.splitlines()
    if not lines or lines[0].strip().upper() != 'APPROVED':
        return False
    # Only an explicit line-leading, unfenced rejection conflicts. Quoted
    # strings, rubric occurrences and negations are not verdicts.
    fence = None
    for line in lines[1:]:
        stripped = line.strip()
        marker = re.match(r'^(```|~~~)', stripped)
        if marker:
            if fence is None: fence = marker.group(1)
            elif fence == marker.group(1): fence = None
            continue
        if fence is None and _REJECTION.fullmatch(stripped):
            return False
    return True

def reviewer_feedback(output):
    text = strip_thought_block(output)
    lines = text.splitlines()
    if lines and _REJECTION.fullmatch(lines[0].strip()):
        first = re.sub(r'^REJECTED(?:[ \t]*:[ \t]*)?', '', lines[0].strip(), count=1, flags=re.I)
        return '\n'.join([first, *lines[1:]]).strip()
    return text
