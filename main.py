from pathlib import Path

from dsl.interpreter import evaluate_all, execute_rules
from dsl.parser import parse_dsl
from reports.result import RuleResult, generate_report
from treesitter.extractor import extract_info
from treesitter.parser import parse_source


PROJECT_ROOT = Path(__file__).resolve().parent


def read_source(path: Path | str) -> str:
    return Path(path).read_text(encoding="utf-8")


def read_rules(path: Path | str) -> str:
    return Path(path).read_text(encoding="utf-8")


def run_pipeline(
    source_path: Path | str = PROJECT_ROOT / "source" / "student_code.py",
    rules_path: Path | str = PROJECT_ROOT / "rules" / "assignment.dsl",
) -> list[RuleResult]:
    source = read_source(source_path)
    cst = parse_source(source)
    program_info = extract_info(cst, source)

    dsl_code = read_rules(rules_path)
    dsl_tree = parse_dsl(dsl_code)

    print(dsl_tree.pretty())

    rules = execute_rules(dsl_tree)
    results = evaluate_all(rules, program_info)
    generate_report(results)
    return results


if __name__ == "__main__":
    run_pipeline()
