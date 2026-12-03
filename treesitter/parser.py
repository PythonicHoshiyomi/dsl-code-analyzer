import tree_sitter_python
from tree_sitter import Language, Node, Parser, Tree


PYTHON_LANGUAGE = Language(tree_sitter_python.language())


def _first_error(node: Node) -> Node | None:
    if node.is_error or node.is_missing:
        return node
    for child in node.children:
        error = _first_error(child)
        if error is not None:
            return error
    return None


def parse_source(source: str) -> Tree:
    tree = Parser(PYTHON_LANGUAGE).parse(source.encode("utf-8"))
    if tree.root_node.has_error:
        error = _first_error(tree.root_node)
        if error is None:
            raise SyntaxError("Python source contains a syntax error")
        row, column = error.start_point
        kind = "missing syntax" if error.is_missing else "invalid syntax"
        raise SyntaxError(f"{kind} at line {row + 1}, column {column + 1}")
    return tree