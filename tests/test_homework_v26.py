"""Stage 2: arrays and nesting tests."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from homework_v26 import translate
class ArrayTests(unittest.TestCase):
    def test_nested(self):
        """Serialize a nested array as nested YAML sequences."""
        self.assertEqual(translate("{1.0. {2.0}}"), "-\n  - 1.0\n  -\n    - 2.0\n")
    def test_empty(self):
        """Serialize an empty array as an empty YAML sequence."""
        self.assertEqual(translate("{}"), "-\n  []\n")
if __name__ == "__main__": unittest.main()
