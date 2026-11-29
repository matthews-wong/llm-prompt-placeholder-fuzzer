.PHONY: validate test fuzz

validate: test fuzz

test:
	python3 -m unittest discover -s tests

# The fenced run must be clean; the naive run is expected to fail, which proves the checks bite.
fuzz:
	python3 -m promptfuzz fixtures/triage.md
	! python3 -m promptfuzz fixtures/triage.md --mode naive > /dev/null
