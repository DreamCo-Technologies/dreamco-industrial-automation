# Operations

Offline PLC-style state machine and safety interlocks.

Buddy discovers this repository through dreamco-repo.json and a reviewed adapter. CI is validation-only. No credentials are required for local tests. Hardware interfaces and external production operations are intentionally disabled until a separate safety review and integration test.

Local tests: PYTHONPATH=src python -m unittest discover -s tests -v

Release only after CI passes, API contracts are reviewed, and the central registry pins the approved commit SHA.
