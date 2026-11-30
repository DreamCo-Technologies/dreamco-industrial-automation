import unittest
from dreamco_industrial.plc import Inputs,InterlockState
class LatchedInterlockTests(unittest.TestCase):
    def test_trip_requires_safe_reset(self):
        state=InterlockState()
        self.assertFalse(state.scan(Inputs(True,True,True)))
        self.assertTrue(state.trip_latched)
        self.assertFalse(state.scan(Inputs(False,True,True)))
        self.assertTrue(state.scan(Inputs(False,True,True),reset_requested=True))
    def test_open_guard_latches_trip(self):
        state=InterlockState()
        self.assertFalse(state.scan(Inputs(False,False,True)))
        self.assertFalse(state.scan(Inputs(False,True,True)))
if __name__=="__main__":unittest.main()
