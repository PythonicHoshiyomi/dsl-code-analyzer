import ast

from tree_sitter import Node, Tree


def _node_text(node: Node | None, source_bytes: bytes) -> str | None:
    if node is None:
        return None
    return source_bytes[node.start_byte : node.end_byte].decode("utf-8")


def _walk(node: Node):
    yield node
    for child in node.children:
        yield from _walk(child)


def _has_main_guard(node: Node, source_bytes: bytes) -> bool:
    if node.type != "if_statement":
        return False
    condition = node.child_by_field_name("condition")
    text = _node_text(condition, source_bytes)
    return text is not None and "__name__" in text and "__main__" in text


def extract_info(tree: Tree, source: str) -> dict[str, object]:
    source_bytes = source.encode("utf-8")
    nodes = list(_walk(tree.root_node))

    function_names = [
        name
        for node in nodes
        if node.type == "function_definition"
        if (name := _node_text(node.child_by_field_name("name"), source_bytes))
        is not None
    ]
    class_names = [
        name
        for node in nodes
        if node.type == "class_definition"
        if (name := _node_text(node.child_by_field_name("name"), source_bytes))
        is not None
    ]
    call_names = [
        name
        for node in nodes
        if node.type == "call"
        if (name := _node_text(node.child_by_field_name("function"), source_bytes))
        is not None
    ]
    numeric_literal_types = []
    for node in nodes:
        if node.type not in {"integer", "float"}:
            continue
        literal_text = source_bytes[node.start_byte : node.end_byte].decode("utf-8")
        literal_value = ast.literal_eval(literal_text)
        if type(literal_value) is int:
            numeric_literal_types.append("int")
        elif type(literal_value) is float:
            numeric_literal_types.append("float")
    import_count = sum(
        node.type in {"import_statement", "import_from_statement"} for node in nodes
    )
    assignment_count = sum(
        node.type in {"assignment", "augmented_assignment", "named_expression"}
        for node in nodes
    )

    return {
        "function_count": len(function_names),
        "function_names": function_names,
        "class_count": len(class_names),
        "class_names": class_names,
        "import_count": import_count,
        "call_count": len(call_names),
        "call_names": call_names,
        "assignment_count": assignment_count,
        "numeric_literal_types": numeric_literal_types,
        "has_main_guard": any(_has_main_guard(node, source_bytes) for node in nodes),
    }