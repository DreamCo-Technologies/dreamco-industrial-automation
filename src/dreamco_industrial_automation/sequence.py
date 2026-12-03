"""Deterministic PLC-style sequence simulation with fail-closed interlocks."""
from __future__ import annotations
from dataclasses import asdict,dataclass
import hashlib,hmac,json
from typing import Any
SCHEMA="dreamco.buddy_envelope.v1"
@dataclass(frozen=True)
class Interlocks:
    emergency_stop_clear:bool
    guard_closed:bool
    pressure_in_range:bool
    operator_authorized:bool
@dataclass(frozen=True)
class Step:
    step_id:str
    action:str
    duration_ms:int
    required_interlocks:tuple[str,...]=( "emergency_stop_clear","guard_closed","operator_authorized")
@dataclass(frozen=True)
class SimulationResult:
    status:str
    completed_steps:tuple[str,...]
    blocked_step:str|None
    simulated_duration_ms:int
    physical_outputs_changed:bool=False
    requires_operator_approval:bool=True
@dataclass(frozen=True)
class BuddyEnvelope:
    task_id:str;target_repository:str;objective:str;issued_at:str;inputs:dict[str,Any];signature:str="";schema:str=SCHEMA
def _canonical(e:BuddyEnvelope)->bytes:
    d=asdict(e);d.pop("signature",None);return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sign_envelope(e:BuddyEnvelope,key:bytes)->BuddyEnvelope:
    if not key:raise ValueError("HMAC key is required")
    return BuddyEnvelope(**{**asdict(e),"signature":hmac.new(key,_canonical(e),hashlib.sha256).hexdigest()})
def verify_envelope(e:BuddyEnvelope,key:bytes,repo:str)->bool:
    if not key or e.schema!=SCHEMA or e.target_repository!=repo:return False
    return hmac.compare_digest(hmac.new(key,_canonical(e),hashlib.sha256).hexdigest(),e.signature)
def simulate_sequence(steps:list[Step],interlocks:Interlocks,max_steps:int=100)->SimulationResult:
    if max_steps<=0 or len(steps)>max_steps:return SimulationResult("BLOCKED_STEP_LIMIT",(),None,0)
    values=asdict(interlocks);seen=set();duration=0;completed=[]
    for step in steps:
        if not step.step_id or step.step_id in seen or step.duration_ms<0 or not step.action.strip():
            return SimulationResult("BLOCKED_INVALID_SEQUENCE",tuple(completed),step.step_id,duration)
        seen.add(step.step_id)
        if any(not values.get(name,False) for name in step.required_interlocks):
            return SimulationResult("BLOCKED_INTERLOCK",tuple(completed),step.step_id,duration)
        duration+=step.duration_ms;completed.append(step.step_id)
    return SimulationResult("SIMULATION_COMPLETE",tuple(completed),None,duration)
