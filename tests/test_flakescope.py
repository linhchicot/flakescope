import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from flakescope.core import report, analyze
from flakescope.__main__ import main
DEMO=os.path.join(os.path.dirname(__file__),"..","demo","run-*.xml")
class T(unittest.TestCase):
    def test_demo(self):
        r=report([DEMO]); self.assertEqual(r["files"],10); self.assertEqual(r["tests"],6)
        self.assertGreaterEqual(r["flaky"],2); self.assertGreater(r["estimated_waste_usd"],0)
        names=[t["name"] for t in r["tests_detail"] if t["flaky"]]
        self.assertNotIn("suite::test_always_broken",names)  # always failing != flaky
        self.assertNotIn("suite::test_login",names)
    def test_ranking(self):
        _,ranked=analyze([DEMO]); flaky=[s for s in ranked if s.flaky]
        self.assertTrue(all(flaky[i].score>=flaky[i+1].score for i in range(len(flaky)-1)))
    def test_no_match_glob_raises(self):
        with self.assertRaises(FileNotFoundError): report(["no-such-dir/run-*.xml"])
    def test_missing_literal_raises_and_cli_exits_2(self):
        with self.assertRaises(FileNotFoundError): report(["no-such-file.xml"])
        self.assertEqual(main(["no-such-dir/run-*.xml"]),2)
if __name__=="__main__": unittest.main()
