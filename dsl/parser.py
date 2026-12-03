from pathlib import Path

from lark import Lark, Tree


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")


def parse_dsl(dsl_code: str) -> Tree:
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    parser = Lark(grammar, parser="lalr")
    return parser.parse(dsl_code)