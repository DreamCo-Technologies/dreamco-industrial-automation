(* Offline IEC 61131-3 Structured Text reference logic.
   Validate and adapt with the target PLC vendor before any real use. *)
IF EmergencyStop OR NOT GuardClosed THEN
    TripLatched := TRUE;
    MotorEnable := FALSE;
END_IF;

IF ResetRequested AND NOT EmergencyStop AND GuardClosed THEN
    TripLatched := FALSE;
END_IF;

IF StartRequested AND NOT TripLatched AND GuardClosed AND NOT EmergencyStop THEN
    MotorEnable := TRUE;
ELSE
    MotorEnable := FALSE;
END_IF;
