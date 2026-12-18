import re,unittest,subprocess,shutil
from pathlib import Path
class MobileAnnotatorTests(unittest.TestCase):
 def setUp(self):
  self.html=(Path(__file__).resolve().parents[1]/"tools"/"cartoon_pose_annotator.html").read_text(encoding="utf-8")
 def test_mobile_pointer_events_and_touch_lock(self):
  self.assertIn('touch-action:none',self.html)
  self.assertIn('pointerdown',self.html);self.assertIn('pointermove',self.html)
  self.assertIn('pointerup',self.html);self.assertIn('pointercancel',self.html)
 def test_progress_can_be_saved_and_restored(self):
  self.assertIn('saveProgress',self.html);self.assertIn('draftFile',self.html)
  self.assertIn('cartoon-pose-progress.json',self.html)
  self.assertIn('draft.annotations',self.html)
 def test_multi_character_and_next_missing_support(self):
  self.assertIn('nextMissing',self.html);self.assertIn('character_id:cid',self.html)
  self.assertIn('missing_landmarks',self.html)
 def test_inline_javascript_syntax(self):
  if not shutil.which("node"): self.skipTest("Node.js is not installed")
  script=re.search(r"<script>(.*?)</script>",self.html,re.S).group(1)
  result=subprocess.run(["node","--check","-"],input=script,text=True,capture_output=True)
  self.assertEqual(result.returncode,0,result.stderr)
 def test_local_only_no_network_fetch(self):
  self.assertNotIn('fetch(',self.html);self.assertNotIn('<script src=',self.html)
  self.assertIn('URL.createObjectURL',self.html)
if __name__=="__main__":unittest.main()
