import re
from typing import Callable, Mapping

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")

Wrap = Callable[[str, str], str]


def placeholders(template: str) -> list[str]:
    """Placeholder names in order of first appearance."""
    return list(dict.fromkeys(PLACEHOLDER.findall(template)))


def render(template: str, values: Mapping[str, str], wrap: Wrap = lambda name, value: value) -> str:
    """Fill placeholders in one pass.

    A single regex pass means text inside a substituted value is never
    scanned again, so a value cannot expand another placeholder.
    """

    def substitute(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in values:
            raise KeyError(f"no value for placeholder {name!r}; known: {sorted(values)}")
        return wrap(name, values[name])

    return PLACEHOLDER.sub(substitute, template)
