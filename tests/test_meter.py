import sys,pathlib,tempfile,json,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from live_meter import render
from setup_meter import configure
class MeterTests(unittest.TestCase):
 def test_render(self):
  s=render({'context_window':{'total_input_tokens':24500,'total_output_tokens':8200,'used_percentage':85,'context_window_size':200000},'rate_limits':{'five_hour':{'used_percentage':32}}})
  for x in ['24,500','8,200','85%','HIGH CONTEXT','5h limit 32%']: self.assertIn(x,s)
 def test_missing(self): self.assertIn('Context % n/a',render({}))
 def test_setup(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'settings.json'; p.write_text('{"other":true,"statusLine":{"command":"old"}}')
   with self.assertRaises(ValueError): configure(p)
   configure(p,True); self.assertTrue(json.loads(p.read_text())['other']); self.assertEqual(len(list(p.parent.glob('*.bak'))),1); self.assertEqual(configure(p),'Already enabled')
