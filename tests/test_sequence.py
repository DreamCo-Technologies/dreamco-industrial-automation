import unittest
from dreamco_industrial_automation.sequence import Interlocks,Step,simulate_sequence,BuddyEnvelope,sign_envelope,verify_envelope
class IndustrialAutomationTests(unittest.TestCase):
    def test_sequence_completes_only_when_interlocks_hold(self):
        steps=[Step("s1","conveyor_start",100),Step("s2","inspect",50)]
        result=simulate_sequence(steps,Interlocks(True,True,True,True))
        self.assertEqual(result.status,"SIMULATION_COMPLETE");self.assertEqual(result.simulated_duration_ms,150);self.assertFalse(result.physical_outputs_changed)
    def test_emergency_stop_blocks_sequence(self):
        result=simulate_sequence([Step("s1","motor_start",10)],Interlocks(False,True,True,True))
        self.assertEqual(result.status,"BLOCKED_INTERLOCK");self.assertEqual(result.completed_steps,())
    def test_step_limit_and_duplicate_ids_fail_closed(self):
        steps=[Step("x","one",1),Step("x","two",1)]
        self.assertEqual(simulate_sequence(steps,Interlocks(True,True,True,True)).status,"BLOCKED_INVALID_SEQUENCE")
        self.assertEqual(simulate_sequence(steps,Interlocks(True,True,True,True),1).status,"BLOCKED_STEP_LIMIT")
    def test_envelope_signature(self):
        e=BuddyEnvelope("t","DreamCo-Technologies/dreamco-industrial-automation","simulate","2026-12-03T00:00:00Z",{})
        s=sign_envelope(e,b"key");self.assertTrue(verify_envelope(s,b"key","DreamCo-Technologies/dreamco-industrial-automation"))
if __name__=="__main__":unittest.main()
