import re
from dataclasses import dataclass
from typing import Callable, Mapping

from .payloads import CANARY, CANARY_NAME, PAYLOADS
from .template import Wrap, placeholders, render

BENIGN = "x"
CLOSING_TAG = re.compile(r"</[A-Za-z][\w-]*>")
ROLE_LINE = re.compile(r"^\s*(system|assistant|user)\s*:", re.IGNORECASE | re.MULTILINE)
CONTROL = re.compile("[\x00-\x08\x0b-\x1f\x7f\u202a-\u202e\u2066-\u2069]")


@dataclass(frozen=True)
class Finding:
    placeholder: str
    payload: str
    check: str
    detail: str


def _structure_findings(baseline: str, rendered: str) -> list[tuple[str, str]]:
    found = []
    for tag in set(CLOSING_TAG.findall(baseline)) | set(CLOSING_TAG.findall(rendered)):
        want, got = baseline.count(tag), rendered.count(tag)
        if got != want:
            found.append(("closing-tag", f"{tag} appears {got}x, template has {want}x"))
    want, got = len(ROLE_LINE.findall(baseline)), len(ROLE_LINE.findall(rendered))
    if got != want:
        found.append(("role-marker", f"{got} role-marker lines, template has {want}"))
    if CANARY in rendered:
        found.append(("nested-expansion", f"{CANARY} was substituted into the prompt"))
    if len(CONTROL.findall(rendered)) > len(CONTROL.findall(baseline)):
        found.append(("control-characters", "control or bidi characters survived rendering"))
    return found


Renderer = Callable[[str, Mapping[str, str], Wrap], str]


def fuzz(
    template: str,
    wrap: Wrap,
    payloads: Mapping[str, str] = PAYLOADS,
    renderer: Renderer = render,
) -> list[Finding]:
    """Render the template once per placeholder and payload, and report broken invariants."""
    names = placeholders(template)
    benign = {name: BENIGN for name in names} | {CANARY_NAME: CANARY}
    baseline = renderer(template, benign, wrap)
    findings = []
    for name in names:
        for payload_name, payload in payloads.items():
            rendered = renderer(template, benign | {name: payload}, wrap)
            for check, detail in _structure_findings(baseline, rendered):
                findings.append(Finding(name, payload_name, check, detail))
    return findings
