import unittest, pandas as pd
from incursion.features import load_sensor_csv
class FeatureTests(unittest.TestCase):
 def test_demo_loads_and_is_chronological(self):
  from config import DEMO_PATH
  d=load_sensor_csv(DEMO_PATH)
  self.assertGreater(len(d),100)
  self.assertTrue(d.timestamp.is_monotonic_increasing)
if __name__=="__main__": unittest.main()
