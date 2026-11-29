LINE_PREFIX = "| "

# Control characters other than tab and newline; bidi overrides can reorder
# text on screen so a reviewer sees something different from the model.
_STRIP = {c: None for c in [*range(0, 9), *range(11, 32), 127, *range(0x202A, 0x202F), *range(0x2066, 0x206A)]}


def fence(name: str, value: str) -> str:
    """Wrap untrusted text so it stays data.

    Angle brackets are escaped so the value cannot forge a closing tag, and
    every line is prefixed so a role marker never starts a line.
    """
    clean = value.translate(_STRIP).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    body = "\n".join(LINE_PREFIX + line for line in clean.split("\n"))
    return f'<untrusted name="{name}">\n{body}\n</untrusted>'
