"""Translate the educational configuration DSL into YAML."""
import sys
from decimal import Decimal
from lark import Lark, Transformer, v_args

GRAMMAR = r"""
start: value*
?value: NUMBER -> number | array
array: "{" [value ("." value)*] "}"
NUMBER: /\d*\.\d+/
%import common.WS
%ignore WS
"""
PARSER = Lark(GRAMMAR, parser="lalr")

@v_args(inline=True)
class Convert(Transformer):
    """Convert number and array syntax to Python values."""
    def number(self, token):
        """Return exact decimal value."""
        return Decimal(str(token))
    def array(self, *items):
        """Build a nested list, omitting the empty optional placeholder."""
        return [item for item in items if item is not None]
    def start(self, *items):
        """Return top-level values."""
        return list(items)

def scalar_yaml(value):
    """Render one decimal as a YAML number."""
    text = format(value, "f")
    return text if "." in text else text + ".0"

def yaml_value(value, level=0):
    """Render a nested list as YAML block sequence lines."""
    indent = "  " * level
    if isinstance(value, Decimal):
        return [indent + scalar_yaml(value)]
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

def translate(source):
    """Parse numbers and nested arrays and serialize them as YAML."""
    values = Convert().transform(PARSER.parse(source))
    lines = []
    for value in values:
        if isinstance(value, list):
            lines.append("-")
            lines.extend(yaml_value(value, 1))
        else:
            lines.append("- " + scalar_yaml(value))
    return "\n".join(lines) + ("\n" if lines else "[]\n")

def main():
    """Read DSL from stdin and write YAML to stdout."""
    sys.stdout.write(translate(sys.stdin.read()))

if __name__ == "__main__":
    main()
