import unittest
from unittest.mock import patch
from local_dependency_check import inspect_local_tools

class LocalDependencyCheckTests(unittest.TestCase):
    def test_reports_local_tools_present(self):
        with patch("local_dependency_check.shutil.which", side_effect=["/usr/bin/ffmpeg","/usr/bin/ffprobe"]):
            result=inspect_local_tools()
        self.assertTrue(result["ready"]); self.assertFalse(result["network_required"])
    def test_fails_closed_when_tool_missing(self):
        with patch("local_dependency_check.shutil.which", side_effect=["/usr/bin/ffmpeg",None]):
            self.assertFalse(inspect_local_tools()["ready"])
if __name__ == "__main__": unittest.main()
