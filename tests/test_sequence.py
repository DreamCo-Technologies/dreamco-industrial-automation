import unittest

from dreamco_industrial_automation.sequence import (
    BuddyEnvelope,
    Interlocks,
    Step,
    sign_envelope,
    simulate_sequence,
    verify_envelope,
)


SAFE = Interlocks(True, True, True, True)


class IndustrialAutomationTests(unittest.TestCase):
    def test_sequence_completes_only_when_all_default_interlocks_hold(self):
        steps = [Step("s1", "conveyor_start", 100), Step("s2", "inspect", 50)]
        result = simulate_sequence(steps, SAFE)
        self.assertEqual(result.status, "SIMULATION_COMPLETE")
        self.assertEqual(result.simulated_duration_ms, 150)
        self.assertFalse(result.physical_outputs_changed)
        self.assertTrue(result.requires_operator_approval)

    def test_pressure_interlock_is_required_by_default(self):
        result = simulate_sequence(
            [Step("s1", "conveyor_start", 10)],
            Interlocks(True, True, False, True),
        )
        self.assertEqual(result.status, "BLOCKED_INTERLOCK")
        self.assertEqual(result.blocked_step, "s1")

    def test_emergency_stop_blocks_sequence(self):
        result = simulate_sequence(
            [Step("s1", "motor_start", 10)],
            Interlocks(False, True, True, True),
        )
        self.assertEqual(result.status, "BLOCKED_INTERLOCK")
        self.assertEqual(result.completed_steps, ())

    def test_step_limit_duplicate_ids_and_bad_actions_fail_closed(self):
        duplicate = [Step("x", "inspect", 1), Step("x", "inspect", 1)]
        self.assertEqual(simulate_sequence(duplicate, SAFE).status, "BLOCKED_INVALID_SEQUENCE")
        self.assertEqual(simulate_sequence(duplicate, SAFE, max_steps=1).status, "BLOCKED_STEP_LIMIT")
        self.assertEqual(simulate_sequence([Step("s", "run shell", 1)], SAFE).status, "BLOCKED_INVALID_SEQUENCE")

    def test_per_step_and_total_duration_are_bounded(self):
        self.assertEqual(
            simulate_sequence([Step("s1", "inspect", 60_001)], SAFE).status,
            "BLOCKED_INVALID_SEQUENCE",
        )
        result = simulate_sequence(
            [Step("s1", "inspect", 600), Step("s2", "inspect", 600)],
            SAFE,
            max_total_duration_ms=1_000,
        )
        self.assertEqual(result.status, "BLOCKED_DURATION_LIMIT")
        self.assertEqual(result.completed_steps, ("s1",))

    def test_invalid_interlock_values_and_limits_fail_closed(self):
        invalid = Interlocks(True, True, True, True)
        object.__setattr__(invalid, "guard_closed", 1)
        self.assertEqual(simulate_sequence([Step("s", "inspect", 1)], invalid).status, "BLOCKED_INVALID_INTERLOCKS")
        self.assertEqual(simulate_sequence([], SAFE, max_steps=0).status, "BLOCKED_INVALID_LIMITS")

    def test_envelope_signature_is_bound_to_repository_and_payload(self):
        envelope = BuddyEnvelope(
            "task-1",
            "DreamCo-Technologies/dreamco-industrial-automation",
            "simulate",
            "2026-12-11T00:00:00Z",
            {},
        )
        signed = sign_envelope(envelope, b"test-key")
        self.assertTrue(verify_envelope(signed, b"test-key", envelope.target_repository))
        self.assertFalse(verify_envelope(signed, b"test-key", "other/repository"))
        changed = BuddyEnvelope(**{**signed.__dict__, "objective": "actuate"})
        self.assertFalse(verify_envelope(changed, b"test-key", envelope.target_repository))
        self.assertFalse(verify_envelope(signed, b"", envelope.target_repository))

    def test_unknown_and_unhashable_interlocks_fail_closed(self):
        unknown = Step("s1", "inspect", 1, ("not_an_interlock",))
        unhashable = Step("s2", "inspect", 1, ([],))
        self.assertEqual(simulate_sequence([unknown], SAFE).status, "BLOCKED_INVALID_SEQUENCE")
        self.assertEqual(simulate_sequence([unhashable], SAFE).status, "BLOCKED_INVALID_SEQUENCE")

    def test_wrong_envelope_type_is_rejected(self):
        self.assertFalse(verify_envelope(object(), b"test-key", "repo"))


if __name__ == "__main__":
    unittest.main()
