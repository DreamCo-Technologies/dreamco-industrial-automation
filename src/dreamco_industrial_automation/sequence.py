"""Deterministic PLC-style sequence simulation with fail-closed interlocks."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import hmac
import json
import re
from typing import Any

SCHEMA = "dreamco.buddy_envelope.v1"
_ALLOWED_INTERLOCKS = frozenset({
    "emergency_stop_clear",
    "guard_closed",
    "pressure_in_range",
    "operator_authorized",
})
_STEP_ID = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
_ACTION = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")


@dataclass(frozen=True)
class Interlocks:
    emergency_stop_clear: bool
    guard_closed: bool
    pressure_in_range: bool
    operator_authorized: bool


@dataclass(frozen=True)
class Step:
    step_id: str
    action: str
    duration_ms: int
    required_interlocks: tuple[str, ...] = (
        "emergency_stop_clear",
        "guard_closed",
        "pressure_in_range",
        "operator_authorized",
    )


@dataclass(frozen=True)
class SimulationResult:
    status: str
    completed_steps: tuple[str, ...]
    blocked_step: str | None
    simulated_duration_ms: int
    physical_outputs_changed: bool = False
    requires_operator_approval: bool = True


@dataclass(frozen=True)
class BuddyEnvelope:
    task_id: str
    target_repository: str
    objective: str
    issued_at: str
    inputs: dict[str, Any]
    signature: str = ""
    schema: str = SCHEMA


def _canonical(envelope: BuddyEnvelope) -> bytes:
    data = asdict(envelope)
    data.pop("signature", None)
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def sign_envelope(envelope: BuddyEnvelope, key: bytes) -> BuddyEnvelope:
    if not isinstance(key, bytes) or not key:
        raise ValueError("a non-empty byte HMAC key is required")
    signature = hmac.new(key, _canonical(envelope), hashlib.sha256).hexdigest()
    return BuddyEnvelope(**{**asdict(envelope), "signature": signature})


def verify_envelope(envelope: BuddyEnvelope, key: bytes, repository: str) -> bool:
    if not isinstance(envelope, BuddyEnvelope):
        return False
    if not isinstance(key, bytes) or not key or not isinstance(repository, str):
        return False
    if envelope.schema != SCHEMA or envelope.target_repository != repository:
        return False
    if not re.fullmatch(r"[0-9a-f]{64}", envelope.signature):
        return False
    expected = hmac.new(key, _canonical(envelope), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, envelope.signature)


def simulate_sequence(
    steps: list[Step],
    interlocks: Interlocks,
    max_steps: int = 100,
    max_step_duration_ms: int = 60_000,
    max_total_duration_ms: int = 3_600_000,
) -> SimulationResult:
    """Simulate a bounded sequence; this function never controls physical outputs."""
    if (
        type(max_steps) is not int
        or not 1 <= max_steps <= 1_000
        or type(max_step_duration_ms) is not int
        or not 1 <= max_step_duration_ms <= 3_600_000
        or type(max_total_duration_ms) is not int
        or not 1 <= max_total_duration_ms <= 86_400_000
    ):
        return SimulationResult("BLOCKED_INVALID_LIMITS", (), None, 0)

    if not isinstance(steps, list) or len(steps) > max_steps:
        return SimulationResult("BLOCKED_STEP_LIMIT", (), None, 0)

    if not isinstance(interlocks, Interlocks):
        return SimulationResult("BLOCKED_INVALID_INTERLOCKS", (), None, 0)

    values = asdict(interlocks)
    if any(type(value) is not bool for value in values.values()):
        return SimulationResult("BLOCKED_INVALID_INTERLOCKS", (), None, 0)

    seen: set[str] = set()
    completed: list[str] = []
    duration = 0

    for step in steps:
        if not isinstance(step, Step):
            return SimulationResult(
                "BLOCKED_INVALID_SEQUENCE", tuple(completed), None, duration
            )
        if (
            not isinstance(step.step_id, str)
            or not _STEP_ID.fullmatch(step.step_id)
            or step.step_id in seen
            or not isinstance(step.action, str)
            or not _ACTION.fullmatch(step.action)
            or type(step.duration_ms) is not int
            or not 0 <= step.duration_ms <= max_step_duration_ms
            or not isinstance(step.required_interlocks, tuple)
            or not step.required_interlocks
            or any(not isinstance(name, str) or name not in _ALLOWED_INTERLOCKS for name in step.required_interlocks)
        ):
            return SimulationResult(
                "BLOCKED_INVALID_SEQUENCE", tuple(completed), step.step_id, duration
            )

        seen.add(step.step_id)
        if any(not values[name] for name in step.required_interlocks):
            return SimulationResult(
                "BLOCKED_INTERLOCK", tuple(completed), step.step_id, duration
            )

        if duration + step.duration_ms > max_total_duration_ms:
            return SimulationResult(
                "BLOCKED_DURATION_LIMIT", tuple(completed), step.step_id, duration
            )

        duration += step.duration_ms
        completed.append(step.step_id)

    return SimulationResult(
        "SIMULATION_COMPLETE", tuple(completed), None, duration
    )
