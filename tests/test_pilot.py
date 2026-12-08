import os,sys,tempfile,unittest,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import pilot
class Tests(unittest.TestCase):
 def test_events(self):
  with tempfile.TemporaryDirectory() as d:
   old=os.environ.get('TOKENPILOT_HOME');os.environ['TOKENPILOT_HOME']=d
   try:
    for i in range(2): pilot.event({'cwd':d,'session_id':'s','tool_name':'Read','tool_input':{'file_path':'a'},'tool_response':'abc','hook_event_name':'PostToolUse'})
    self.assertEqual(pilot.report(d)['repeat_candidates'],1)
   finally:
    if old is None: os.environ.pop('TOKENPILOT_HOME',None)
    else: os.environ['TOKENPILOT_HOME']=old
 def test_scope(self):
  self.assertEqual(pilot.scope_check('/tmp','src/a',['src']),0)
  self.assertEqual(pilot.scope_check('/tmp','other/a',['src']),1)
 def test_doctor(self):
  with tempfile.TemporaryDirectory() as d:
   pathlib.Path(d,'CLAUDE.md').write_text('hello');self.assertTrue(any(x['bytes']==5 for x in pilot.doctor(d)))
