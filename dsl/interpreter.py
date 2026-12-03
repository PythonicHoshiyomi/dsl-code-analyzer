import ast
from collections.abc import Container, Mapping, Sequence
from dataclasses import dataclass
from operator import eq, ge, gt, le, lt, ne

from lark import Token, Transformer, Tree

from reports.result import RuleResult


@dataclass(frozen=True)
class Condition:
    field: str
    operator: str
    expected: object


@dataclass(frozen=True)
class Rule:
    name: str
    condition: Condition
    message: str


class _RuleTransformer(Transformer):
    def start(self, children: list[Rule]) -> list[Rule]:
        return children

    def rule(self, children: list[object]) -> Rule:
        name, condition, message = children
        if not isinstance(condition, Condition):
            raise TypeError("DSL rule is missing a valid condition")
        if isinstance(message, Token):
            message = ast.literal_eval(str(message))
        if not isinstance(message, str):
            raise TypeError("DSL rule is missing a valid message")
        return Rule(str(name), condition, message)

    def condition(self, children: list[object]) -> Condition:
        condition = children[0]
        if not isinstance(condition, Condition):
            raise TypeError("DSL condition is invalid")
        return condition

    def comparison(self, children: list[object]) -> Condition:
        field, operator, expected = children
        return Condition(str(field), str(operator), expected)

    def type_check(self, children: list[object]) -> Condition:
        field, numeric_type = children
        return Condition(str(field), "has_type", str(numeric_type))

    def string(self, children: list[Token]) -> str:
        return ast.literal_eval(str(children[0]))

    def number(self, children: list[Token]) -> int | float:
        value = ast.literal_eval(str(children[0]))
        if not isinstance(value, (int, float)):
            raise ValueError("DSL numeric values must be integers or decimals")
        return value

    def true(self, _children: list[object]) -> bool:
        if _children:
            raise TypeError("Boolean literals cannot have child values")
        return True

    def false(self, _children: list[object]) -> bool:
        if _children:
            raise TypeError("Boolean literals cannot have child values")
        return False


def execute_rules(dsl_tree: Tree) -> list[Rule]:
    transformed = _RuleTransformer().transform(dsl_tree)
    if not isinstance(transformed, list):
        raise TypeError("DSL must contain a list of rules")
    return transformed


_COMPARISONS = {
    "==": eq,
    "!=": ne,
    ">": gt,
    ">=": ge,
    "<": lt,
    "<=": le,
}


def evaluate_all(
    rules: Sequence[Rule], program_info: Mapping[str, object]
) -> list[RuleResult]:
    results = []
    for rule in rules:
        field = rule.condition.field
        if field not in program_info:
            raise KeyError(f"Rule '{rule.name}' refers to unknown program field '{field}'")

        actual = program_info[field]
        operator = rule.condition.operator
        if operator == "has_type":
            expected = rule.condition.expected
            if not isinstance(expected, str) or expected not in {"int", "float"}:
                raise ValueError(
                    f"Rule '{rule.name}' uses unsupported numeric type {expected!r}"
                )
            if not isinstance(actual, Sequence) or isinstance(actual, str):
                raise TypeError(
                    f"Rule '{rule.name}' uses 'has_type' on non-sequence field '{field}'"
                )
            passed = expected in actual
        elif operator == "contains":
            if not isinstance(actual, Container):
                raise TypeError(
                    f"Rule '{rule.name}' uses 'contains' on non-container field '{field}'"
                )
            passed = rule.condition.expected in actual
        else:
            passed = _COMPARISONS[operator](actual, rule.condition.expected)

        results.append(
            RuleResult(
                name=rule.name,
                passed=bool(passed),
                message=rule.message,
                field=field,
                actual=actual,
                expected=rule.condition.expected,
            )
        )
    return results