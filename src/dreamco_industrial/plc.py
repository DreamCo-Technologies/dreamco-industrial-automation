from dataclasses import dataclass
@dataclass(frozen=True)
class Inputs:
    emergency_stop: bool
    guard_closed: bool
    start_requested: bool
def next_output(inputs: Inputs) -> bool:
    return bool(inputs.start_requested and inputs.guard_closed and not inputs.emergency_stop)
