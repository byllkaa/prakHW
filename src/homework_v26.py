"""Translate the educational configuration DSL into YAML."""
from __future__ import annotations
import sys
from decimal import Decimal
from typing import Any
from lark import Lark, Transformer, v_args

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

@v_args(inline=True)
class Evaluate(Transformer):
    """Evaluate values and compile-time constant definitions in order."""
    def __init__(self):
        """Initialize an empty ordered constant table."""
        super().__init__()
        self.constants = {}
    def number(self, token):
        """Convert a number to Decimal."""
        return Decimal(str(token))
    def array(self, *items):
        """Construct a nested list and skip an empty optional placeholder."""
        return [item for item in items if item is not None]
    def reference(self, name):
        """Resolve an earlier constant reference."""
        key = str(name)
        if key not in self.constants:
            raise ValueError("Undefined constant: " + key)
        return self.constants[key]
    def define_stmt(self, name, value):
        """Save a compile-time constant and omit it from output."""
        key = str(name)
        if key in self.constants:
            raise ValueError("Duplicate constant: " + key)
        self.constants[key] = value
        return None
    def start(self, *items):
        """Return output values without declaration statements."""
        return [item for item in items if item is not None]

PARSER = Lark(GRAMMAR, parser="lalr")

def scalar_yaml(value: Decimal) -> str:
    """Render a decimal as an unquoted YAML number."""
    text = format(value, "f")
    return text if "." in text else text + ".0"

def yaml_value(value: Any, level: int = 0) -> list[str]:
    """Render one value as indented YAML block sequence lines."""
    indent = "  " * level
    if isinstance(value, Decimal):
        return [indent + scalar_yaml(value)]
    if not isinstance(value, list):
        raise TypeError("Unsupported value type: " + type(value).__name__)
    if not value:
        return [indent + "[]"]
    lines = []
    for item in value:
        if isinstance(item, list):
            lines.append(indent + "-")
            lines.extend(yaml_value(item, level + 1))
        else:
            lines.append(indent + "- " + scalar_yaml(item))
    return lines

def to_yaml(values: list[Any]) -> str:
    """Serialize top-level values as a YAML sequence."""
    lines = []
    for value in values:
        if isinstance(value, list):
            lines.append("-")
            lines.extend(yaml_value(value, 1))
        else:
            lines.append("- " + scalar_yaml(value))
    return "\n".join(lines) + ("\n" if lines else "[]\n")

def translate(source: str) -> str:
    """Parse, evaluate and serialize one DSL document."""
    return to_yaml(Evaluate().transform(PARSER.parse(source)))

def main():
    """Read DSL from stdin and write YAML to stdout."""
    sys.stdout.write(translate(sys.stdin.read()))

if __name__ == "__main__":
    main()
