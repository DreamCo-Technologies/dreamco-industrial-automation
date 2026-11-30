from dataclasses import dataclass
@dataclass(frozen=True)
class Inputs:
    emergency_stop: bool
    guard_closed: bool
    start_requested: bool
def next_output(inputs: Inputs) -> bool:
    return bool(inputs.start_requested and inputs.guard_closed and not inputs.emergency_stop)

@dataclass
class InterlockState:
    trip_latched: bool = False
    motor_enabled: bool = False
    def scan(self, inputs: Inputs, reset_requested: bool = False) -> bool:
        if inputs.emergency_stop or not inputs.guard_closed:
            self.trip_latched = True
            self.motor_enabled = False
            return self.motor_enabled
        if reset_requested and inputs.guard_closed and not inputs.emergency_stop:
            self.trip_latched = False
        self.motor_enabled = bool(inputs.start_requested and not self.trip_latched)
        return self.motor_enabled
