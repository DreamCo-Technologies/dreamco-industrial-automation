# dreamco-industrial-automation

Industrial automation, PLC concepts, safety interlocks, and manufacturing process simulation for the DreamCo engineering network.

## Working vertical slice

The package provides a deterministic PLC-style sequence simulator. It validates step IDs, bounds execution length, checks emergency-stop/guard/pressure/operator interlocks, and produces an auditable simulation result. It never connects to a PLC, fieldbus, motor, robot, or physical actuator.

## Safety boundary

Physical process changes require a separate, certified control system and qualified operator approval. A simulation-complete status is not authorization to execute a real-world sequence.

## Development

```bash
python -m pip install --no-deps --no-build-isolation .
python -m unittest discover -s tests -v
```
