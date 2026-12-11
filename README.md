# dreamco-industrial-automation

PLC programming, Ladder Logic, Structured Text, industrial protocols, process simulation for DreamCo engineering network.

## Working vertical slices

- Offline PLC-style interlock state simulation in `src/dreamco_industrial/plc.py`.
- Bounded, deterministic process-sequence simulation in `src/dreamco_industrial_automation/sequence.py`.
- HMAC-bound Buddy envelope verification for repository-scoped simulation requests.

The sequence simulator validates step IDs, action labels, execution length, per-step and total simulated duration, emergency-stop, guard, pressure, and operator-authorization interlocks. It emits an auditable simulation result and never controls physical outputs.

## Safety boundary

This repository is simulation-only. It does not connect to a PLC, fieldbus, motor, robot, or physical actuator. Physical process changes require a separate certified control system, qualified engineering review, and operator approval. A simulation-complete status is not authorization to execute a real-world sequence.

## Development

```bash
python -m pip install --no-deps --no-build-isolation .
PYTHONPATH=src python -m unittest discover -s tests -v
```
