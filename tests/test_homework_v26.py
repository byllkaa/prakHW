"""Tests for all DSL constructs, nesting, semantics and CLI behavior."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from homework_v26 import EvaluationError, translate


class TranslationTests(unittest.TestCase):
    """Exercise accepted syntax, YAML output and meaningful failures."""

    def test_decimal_forms_and_precision(self):
        """Check accepted decimal tokens and preserve precision."""
        self.assertEqual(translate(".25 12.500"), "- 0.25\n- 12.500\n")

    def test_arrays_empty_and_mixed(self):
        """Render empty and mixed arrays as YAML sequences."""
        expected = "-\n  []\n-\n  - 1.0\n  - 0.5\n"
        self.assertEqual(translate("{} {1.0. .5}"), expected)

    def test_nested_arrays(self):
        """Preserve several nested array levels in YAML."""
        self.assertEqual(
            translate("{1.0. {2.0. {3.0}}}"),
            "-\n  - 1.0\n  -\n    - 2.0\n    -\n      - 3.0\n",
        )

    def test_define_reference_and_array_reference(self):
        """Resolve repeated references to an array constant."""
        self.assertEqual(
            translate("(define item {1.0. {2.0}}) |item| |item|"),
            "-\n  - 1.0\n  -\n    - 2.0\n-\n  - 1.0\n  -\n    - 2.0\n",
        )

    def test_constants_do_not_appear_as_output(self):
        """Omit compile-time definitions from YAML."""
        self.assertEqual(translate("(define x .8)"), "[]\n")

    def test_nested_reference_in_array(self):
        """Resolve constants inside nested arrays."""
        source = "(define x .3) { |x|. {|x|} }"
        expected = "-\n  - 0.3\n  -\n    - 0.3\n"
        self.assertEqual(translate(source), expected)

    def test_undefined_reference(self):
        """Reject references to unknown constants."""
        message = "Undefined constant: missing"
        with self.assertRaisesRegex(EvaluationError, message):
            translate("|missing|")

    def test_forward_reference_is_rejected(self):
        """Reject constants referenced before declaration."""
        message = "Undefined constant: later"
        with self.assertRaisesRegex(EvaluationError, message):
            translate("|later| (define later .2)")

    def test_duplicate_definition_is_rejected(self):
        """Reject duplicate compile-time declarations."""
        with self.assertRaisesRegex(EvaluationError, "Duplicate constant: x"):
            translate("(define x .1) (define x .2)")

    def test_invalid_syntax_reports_location(self):
        """Report the source location for syntax errors."""
        message = "Syntax error at line 1, column"
        with self.assertRaisesRegex(ValueError, message):
            translate("{1.0, 2.0}")

    def test_identifier_and_number_restrictions(self):
        """Reject invalid identifiers and number forms."""
        for source in ("1", "1.", "9name", "(define 9x .1)"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                translate(source)

    def test_cli_stderr_and_exit_code(self):
        """Send CLI errors to stderr with nonzero status."""
        script = Path(__file__).resolve().parents[1] / "src" / "homework_v26.py"
        result = subprocess.run(
            [sys.executable, str(script)], input="|absent|", text=True,
            capture_output=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("Undefined constant", result.stderr)


if __name__ == "__main__":
    unittest.main()
