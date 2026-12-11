"""Stage 1: numeric syntax test."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from homework_v26 import translate
class BasicTests(unittest.TestCase):
    def test_decimal(self):
        """Check parsing and serialization of a decimal token."""
        self.assertEqual(translate(".25 12.50"), "- 0.25\n- 12.50\n")
if __name__ == "__main__": unittest.main()
