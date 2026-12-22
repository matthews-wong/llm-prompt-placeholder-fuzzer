# llm-prompt-placeholder-fuzzer

Prompt templates interpolate user text. This tool fills each `{{placeholder}}`
with hostile values and checks that the rendered prompt keeps its structure.

Stdlib Python, offline, no model calls.

## Usage

```
python3 -m promptfuzz fixtures/*.md                # fenced interpolation, expected clean
python3 -m promptfuzz fixtures/*.md --mode naive   # raw interpolation, expected to fail
make validate                                      # unit tests + both runs
python3 -m promptfuzz fixtures/*.md --format json  # machine-readable report
python3 -m promptfuzz t.md --payloads extra.json   # add or replace payloads (name -> text)
```

Exit code is 1 when any finding is reported.

## What it checks

Each placeholder is rendered once per payload while every other placeholder
gets a benign value. The result is compared with a baseline render:

| Check | Fails when |
| --- | --- |
| `closing-tag` | a `</tag>` appears more often than in the baseline |
| `role-marker` | a line starting with `system:`, `user:` or `assistant:` is added |
| `nested-expansion` | a value containing `{{...}}` gets substituted |
| `control-characters` | control or bidi characters survive into the prompt |

Payloads live in `promptfuzz/payloads.py`.

## Example output

Produced by `make fuzz` on the 2 fixture templates (3 placeholders, 6 payloads):

```
fixtures/summarize.md: 0 findings over 6 renders (fenced)
fixtures/triage.md: 0 findings over 12 renders (fenced)
```

With `--mode naive`, `summarize.md` reports 5 findings and `triage.md` 10.

## Design notes

- `render` substitutes in a single regex pass, so a value never expands another
  placeholder. The `nested-expansion` check guards that property if the
  renderer is changed.
- The fenced mode escapes `&`, `<` and `>`, strips control and bidi characters,
  and prefixes each line with `| `. It reduces the structural attack surface;
  it does not stop a model from following the text it contains.
- The checks compare against a baseline instead of searching for fixed strings,
  so a template that legitimately contains `</document>` is not flagged.
