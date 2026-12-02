# Tiny Brains output formatter: one consistent, clean shape for every deterministic answer.
# It never changes the first line of an answer, because follow-up detection
# (find_last_topic, detect_theory_answer, detect_code_answer) reads that heading.
import re
from typing import List, Optional

# Robotic openers such as "Certainly!", "Sure, here is the code:" or "As an AI language model, ...".
_FILLER_OPENER = re.compile(
    r"^(?:(?:certainly|sure|absolutely|of\s+course|great\s+question|good\s+question)\s*[!.,:]*\s+)?"
    r"(?:(?:here\s+(?:is|are|'s)|below\s+is)\b[^:\n]{0,80}:\s+)?",
    re.I,
)
_AS_AN_AI = re.compile(r"^as\s+an?\s+(?:ai|artificial\s+intelligence)(?:\s+(?:language\s+)?model)?\b[^.!,\n]*[.!,]\s*", re.I)

_TOOL_LABELS = {
    "calc": (re.compile(r"^calculated\s+result:\s*", re.I), "**Result:** "),
    "convert": (re.compile(r"^conversion\s+result:\s*", re.I), "**Conversion:** "),
}


def _strip_filler(text: str) -> str:
    """Remove a robotic opener, keeping the rest of the answer and its capitalisation."""
    if text.startswith("#"):
        return text  # generated answers open with a heading that follow-ups rely on
    out = _AS_AN_AI.sub("", text, count=1)
    out = _FILLER_OPENER.sub("", out, count=1)
    if not out.strip():
        return text  # the whole message was the "filler" (e.g. a plain "Sure."), keep it
    if out != text and out[0].islower():
        out = out[0].upper() + out[1:]
    return out


def _is_fence(line: str) -> bool:
    """True for a line that opens or closes a fenced code block (an odd number of ``` markers)."""
    s = line.lstrip()
    return s.startswith("```") and s.count("```") % 2 == 1


def _space_blocks(text: str) -> str:
    """Blank lines around headings and code fences, no trailing spaces, at most one blank line in a row.
    Text inside fenced code blocks is left exactly as written."""
    lines = text.split("\n")
    out: List[str] = []
    in_code = False

    def blank_before():
        if out and out[-1].strip():
            out.append("")

    for line in lines:
        if in_code:
            out.append(line)
            if _is_fence(line):
                in_code = False
                out.append("")  # blank line after a code block; collapsed below if doubled
            continue
        if _is_fence(line):
            blank_before()
            out.append(line.rstrip())
            in_code = True
            continue
        stripped = line.rstrip()
        if re.match(r"^#{1,6}\s", stripped):
            blank_before()
        # List items are kept exactly in place: numbered steps often have indented detail lines
        # between them, and a blank line there would break the list.
        if not stripped and (not out or not out[-1].strip()):
            continue  # collapse runs of blank lines
        out.append(stripped)
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out)


def format_clean_response(text: str, source: str = "", tool_used: Optional[str] = None) -> str:
    """The cleaned answer text. Safe to call on any deterministic reply."""
    if not text:
        return text
    out = text.strip("\n")
    if tool_used in _TOOL_LABELS:
        rx, label = _TOOL_LABELS[tool_used]
        if rx.match(out):
            return label + rx.sub("", out, count=1).strip()
    out = _strip_filler(out)
    if "\n" in out:
        out = _space_blocks(out)
    return out.strip()
