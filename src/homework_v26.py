"""Translate the educational configuration DSL into YAML."""
from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError

GRAMMAR = r"""
start: statement*
?statement: define_stmt | value

define_stmt: "(" "define" NAME value ")"
?value: NUMBER -> number
      | array
      | reference
array: "{" [value ("." value)*] "}"
reference: "|" NAME "|"
NUMBER: /\d*\.\d+/
NAME: /[_a-zA-Z][_a-zA-Z0-9]*/
%import common.WS
%ignore WS
"""


class EvaluationError(ValueError):
    """Raised for invalid constant declaration or reference semantics."""


@v_args(inline=True)
class Evaluate(Transformer):
    """Evaluate syntax nodes, registering definitions in source order."""

    def __init__(self) -> None:
        """Initialize the per-document constant table."""
        super().__init__()
        self.constants: dict[str, Any] = {}

    def number(self, token: Any) -> Decimal:
        """Convert a numeric token without losing decimal precision."""
        return Decimal(str(token))

    def array(self, *items: Any) -> list[Any]:
        """Construct an array from recursively evaluated elements."""
        return [item for item in items if item is not None]

    def reference(self, name: Any) -> Any:
        """Resolve a previously declared constant."""
        key = str(name)
        if key not in self.constants:
            raise EvaluationError(f"Undefined constant: {key}")
        return self.constants[key]

    def define_stmt(self, name: Any, value: Any) -> None:
        """Register a constant and reject duplicate declarations."""
        key = str(name)
        if key in self.constants:
            raise EvaluationError(f"Duplicate constant: {key}")
        self.constants[key] = value
        return None

    def start(self, *items: Any) -> list[Any]:
        """Return top-level values, omitting compile-time declarations."""
        return [item for item in items if item is not None]


PARSER = Lark(GRAMMAR, parser="lalr")


def scalar_yaml(value: Decimal) -> str:
    """Render a decimal as an unquoted YAML number, preserving its scale."""
    text = format(value, "f")
    return text if "." in text else text + ".0"


def yaml_value(value: Any, level: int = 0) -> list[str]:
    """Render a value as indented YAML block sequence lines."""
    indent = "  " * level
    if isinstance(value, Decimal):
        return [indent + scalar_yaml(value)]
    if not isinstance(value, list):
        raise TypeError(f"Unsupported value type: {type(value).__name__}")
    if not value:
        return [indent + "[]"]
    lines: list[str] = []
    for item in value:
        if isinstance(item, list):
            nested = yaml_value(item, level + 1)
            lines.append(indent + "-")
            lines.extend(nested)
        else:
            lines.append(indent + "- " + scalar_yaml(item))
    return lines


def to_yaml(values: list[Any]) -> str:
    """Serialize top-level values as a YAML sequence."""
    lines: list[str] = []
    for value in values:
        if isinstance(value, list):
            lines.append("-")
            lines.extend(yaml_value(value, 1))
        else:
            lines.append("- " + scalar_yaml(value))
    return "\n".join(lines) + ("\n" if lines else "[]\n")


def translate(source: str) -> str:
    """Parse, evaluate and serialize one complete DSL document."""
    try:
        values = Evaluate().transform(PARSER.parse(source))
    except UnexpectedInput as error:
        context = error.get_context(source, span=20).strip()
        raise ValueError(
            f"Syntax error at line {error.line}, "
            f"column {error.column}: {context}"
        ) from error
    except VisitError as error:
        if isinstance(error.orig_exc, EvaluationError):
            raise error.orig_exc from error
        raise
    return to_yaml(values)


def main() -> int:
    """Read stdin and write YAML to stdout, reporting failures on stderr."""
    source = sys.stdin.read()
    try:
        sys.stdout.write(translate(source))
    except (ValueError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
