from dataclasses import dataclass


@dataclass(frozen=True)
class RuleResult:
    name: str
    passed: bool
    message: str
    field: str
    actual: object
    expected: object


def generate_report(results: list[RuleResult]) -> str:
    lines = ["Analysis report", "==============="]
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        lines.append(
            f"{status} {result.name}: {result.message} "
            f"({result.field}={result.actual!r}, expected {result.expected!r})"
        )

    passed_count = sum(result.passed for result in results)
    failed_count = len(results) - passed_count
    lines.extend(
        [
            "---------------",
            f"Summary: {passed_count} passed, {failed_count} failed, "
            f"{len(results)} total",
        ]
    )
    report = "\n".join(lines)
    print(report)
    return report