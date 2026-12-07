import unittest
from dreamco_industrial.plc import Inputs,next_output
class InterlockTests(unittest.TestCase):
 def test_permissive(self):self.assertTrue(next_output(Inputs(False,True,True)))
 def test_estop(self):self.assertFalse(next_output(Inputs(True,True,True)))
 def test_guard(self):self.assertFalse(next_output(Inputs(False,False,True)))
 def test_no_start(self):self.assertFalse(next_output(Inputs(False,True,False)))
if __name__=="__main__":unittest.main()
