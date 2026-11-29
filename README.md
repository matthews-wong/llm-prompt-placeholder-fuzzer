# llm-prompt-placeholder-fuzzer

Prompt templates interpolate user text. This tool fills each placeholder with
hostile values (a forged closing tag, a role marker, a nested placeholder) and
checks that the rendered prompt keeps its structure.

Stdlib Python, offline, no model calls.
