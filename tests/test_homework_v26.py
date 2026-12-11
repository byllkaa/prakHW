"""Stage 3: ordered definitions and references tests."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from homework_v26 import translate
class ConstantTests(unittest.TestCase):
    def test_reference(self):
        """Resolve a declared compile-time constant."""
        self.assertEqual(translate("(define x .4) |x|"), "- 0.4\n")
    def test_nested_reference(self):
        """Resolve a constant inside an array."""
        self.assertEqual(translate("(define x .2) {|x|}"), "-\n  - 0.2\n")
if __name__ == "__main__": unittest.main()
