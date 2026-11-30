(* Offline IEC 61131-3 Structured Text reference logic.
   Validate and adapt with the target PLC vendor before any real use. *)
VAR
    StartTrigger : R_TRIG;
END_VAR

StartTrigger(CLK := StartRequested);

IF EmergencyStop OR NOT GuardClosed THEN
    TripLatched := TRUE;
    MotorEnable := FALSE;
END_IF;

IF ResetRequested AND NOT EmergencyStop AND GuardClosed THEN
    TripLatched := FALSE;
    MotorEnable := FALSE;
END_IF;

IF StartTrigger.Q AND NOT TripLatched AND GuardClosed AND NOT EmergencyStop THEN
    MotorEnable := TRUE;
END_IF;

IF NOT StartRequested OR TripLatched OR EmergencyStop OR NOT GuardClosed THEN
    MotorEnable := FALSE;
END_IF;
