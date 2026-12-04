import unittest
from dreamco_industrial.plc import Inputs, InterlockState

class LatchedInterlockTests(unittest.TestCase):
    def test_trip_requires_safe_reset_and_new_start_edge(self):
        state = InterlockState()
        self.assertFalse(state.scan(Inputs(True, True, True)))
        self.assertTrue(state.trip_latched)
        self.assertFalse(state.scan(Inputs(False, True, True)))
        self.assertFalse(state.scan(Inputs(False, True, True), reset_requested=True))
        self.assertFalse(state.scan(Inputs(False, True, True)))
        self.assertFalse(state.scan(Inputs(False, True, False)))
        self.assertTrue(state.scan(Inputs(False, True, True)))

    def test_open_guard_latches_trip(self):
        state = InterlockState()
        self.assertFalse(state.scan(Inputs(False, False, True)))
        self.assertFalse(state.scan(Inputs(False, True, True)))

if __name__ == "__main__":
    unittest.main()
