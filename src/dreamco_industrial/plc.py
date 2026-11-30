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
    start_was_requested: bool = False

    def scan(self, inputs: Inputs, reset_requested: bool = False) -> bool:
        if inputs.emergency_stop or not inputs.guard_closed:
            self.trip_latched = True
            self.motor_enabled = False
            self.start_was_requested = inputs.start_requested
            return False
        if reset_requested and self.trip_latched:
            self.trip_latched = False
            self.motor_enabled = False
            self.start_was_requested = inputs.start_requested
            return False
        if self.trip_latched:
            self.motor_enabled = False
            self.start_was_requested = inputs.start_requested
            return False
        start_edge = inputs.start_requested and not self.start_was_requested
        if not inputs.start_requested:
            self.motor_enabled = False
        elif start_edge:
            self.motor_enabled = True
        self.start_was_requested = inputs.start_requested
        return self.motor_enabled
