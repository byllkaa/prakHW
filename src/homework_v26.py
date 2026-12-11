"""Translate the educational configuration DSL into YAML."""
import sys
from decimal import Decimal
from lark import Lark, Transformer, v_args

GRAMMAR = r"""
start: value*
?value: NUMBER -> number
NUMBER: /\d*\.\d+/
%import common.WS
%ignore WS
"""
PARSER = Lark(GRAMMAR, parser="lalr")

@v_args(inline=True)
class Convert(Transformer):
    """Convert numeric tokens to exact decimal values."""
    def number(self, token):
        """Return a decimal number without binary float rounding."""
        return Decimal(str(token))
    def start(self, *items):
        """Return parsed top-level values."""
        return list(items)

def translate(source):
    """Parse numeric DSL values and render a YAML sequence."""
    values = Convert().transform(PARSER.parse(source))
    return "".join("- {}\n".format(format(value, "f")) for value in values) or "[]\n"

def main():
    """Read DSL from stdin and write YAML to stdout."""
    sys.stdout.write(translate(sys.stdin.read()))

if __name__ == "__main__":
    main()
