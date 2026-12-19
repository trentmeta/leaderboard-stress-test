from fractions import Fraction
import json, subprocess, sys, unittest
from pathlib import Path
from test_stress import panel
from tipping import tipping


class Tests(unittest.TestCase):
    def test_threshold_and_witness(self):
        data=panel([("big",True,False)]*3+[("small",False,True)])
        o=tipping(data)
        m=o["nearest_loss_of_unique_lead"]
        self.assertEqual(m["tie_threshold_tv"],"1/4")
        self.assertEqual(m["witness_weights"],{"big":"1/2","small":"1/2"})
        self.assertEqual(m["strict_reversal_infimum_tv"],"1/4")

    def test_only_tie(self):
        o=tipping(panel([("a",True,False),("b",False,False)]))
        self.assertEqual(o["nearest_loss_of_unique_lead"]["tie_threshold_tv"],"1/2")
        self.assertIsNone(o["closest_strict_reversal_infimum"])

    def test_cannot_tie_or_baseline_tied(self):
        o=tipping(panel([("a",True,False),("b",True,False)]))
        self.assertIsNone(o["nearest_loss_of_unique_lead"])
        self.assertEqual(tipping(panel([("a",True,False),("b",False,True)]))["status"],"baseline_tied")

    def test_cap_zero_and_tie_only(self):
        data=panel([("a",True,False)]*3+[("b",False,True)])
        self.assertIsNone(tipping(data,Fraction(0))["nearest_loss_of_unique_lead"])
        capped=tipping(data,Fraction(1))
        self.assertEqual(capped["nearest_loss_of_unique_lead"]["tie_threshold_tv"],"1/4")
        self.assertIsNone(capped["closest_strict_reversal_infimum"])

    def test_cli(self):
        script=str(Path(__file__).with_name("tipping.py"))
        p=subprocess.run([sys.executable,script,"-"],input=json.dumps(panel([("a",True,False)])),capture_output=True,text=True)
        self.assertEqual(p.returncode,0)
        self.assertEqual(json.loads(p.stdout)["leader"],"A")
        p=subprocess.run([sys.executable,script,"-"],input="{}",capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
