"""Static dependency checks; architectural guardrails, not a security sandbox."""

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path


def load_rules(root: Path) -> dict:
    return json.loads((root / "architecture/constraints.json").read_text(encoding="utf-8"))


def validate_rule_graph(rules: dict) -> list[str]:
    graph = rules["components"]
    visited, active = set(), set()
    failures = []

    def visit(name):
        if name in active:
            failures.append(f"Dependency policy contains a cycle at {name}")
            return
        if name in visited:
            return
        active.add(name)
        for target in graph[name]["depends_on"]:
            if target == name:
                continue
            if target not in graph:
                failures.append(f"Unknown component in dependency policy: {target}")
            else:
                visit(target)
        active.remove(name)
        visited.add(name)

    for name in graph:
        visit(name)
    return failures


def component(module: str, rules: dict) -> str | None:
    if module == "eng01":
        return "package"
    parts = module.split(".")
    if len(parts) < 2 or parts[0] != "eng01":
        return None
    name = parts[1]
    if name in rules["entrypoints"]:
        return "entrypoint"
    return name if name in rules["components"] else None


def validate_import(source: str, target: str, rules: dict) -> str | None:
    owner = component(source, rules)
    if owner is None:
        return f"Unassigned source module: {source}"
    destination = component(target, rules)
    if target == "eng01" or target == "eng01.__version__":
        return None
    if target.startswith("eng01."):
        if destination is None:
            return f"Unknown ENG01 module: {target}"
        if destination == owner:
            return None
        if destination not in rules["components"][owner]["depends_on"]:
            return f"Forbidden dependency: {owner} -> {destination} ({target})"
        if destination != "entrypoint" and target not in rules["public_modules"]:
            return f"Cross-boundary private import: {target}; use its public facade"
        return None
    if owner in rules["pure_components"]:
        for forbidden in rules["forbidden_io_modules"]:
            if target == forbidden or target.startswith(forbidden + "."):
                return f"I/O import in pure component: {target}"
    top = target.split(".")[0]
    if top in sys.stdlib_module_names or top == "__future__":
        return None
    if top not in rules["components"][owner]["third_party"]:
        return f"Third-party dependency not allowed in {owner}: {target}"
    return None


def check_source(source: str, module: str, is_package: bool, rules: dict) -> list[str]:
    tree = ast.parse(source)
    errors = []
    package = module if is_package else module.rpartition(".")[0]
    dynamic_functions = {"__import__", "importlib.import_module"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "importlib":
                    dynamic_functions.add((alias.asname or "importlib") + ".import_module")
        if isinstance(node, ast.ImportFrom) and node.module in {"importlib", "builtins"}:
            for alias in node.names:
                if alias.name in {"import_module", "__import__"}:
                    dynamic_functions.add(alias.asname or alias.name)
    if component(module, rules) is None:
        errors.append(f"Unassigned module: {module}")
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Import):
            targets = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            target = node.module or ""
            if node.level:
                target = importlib.util.resolve_name("." * node.level + target, package)
            if target == "eng01":
                targets = [f"eng01.{alias.name}" for alias in node.names]
            else:
                targets = [target]
            if any(alias.name == "*" for alias in node.names):
                errors.append(f"line {node.lineno}: star imports hide boundary ownership")
        elif isinstance(node, ast.Call):
            name = ast.unparse(node.func)
            if name in dynamic_functions:
                errors.append(f"line {node.lineno}: dynamic import requires explicit architectural review")
        for target in targets:
            violation = validate_import(module, target, rules)
            if violation:
                errors.append(f"line {node.lineno}: {violation}")
    return errors


def check_frontend_import(path: Path, target: str, frontend_root: Path) -> str | None:
    if target.startswith("/"):
        return "Absolute filesystem imports are not allowed in frontend source"
    if target.startswith("."):
        resolved = (path.parent / target).resolve()
        if not resolved.is_relative_to(frontend_root.resolve()):
            return "Frontend import escapes its boundary; use HTTP/contracts instead"
    if target.startswith("eng01"):
        return "Frontend must not import Python modules"
    return None


def check_project(root: Path) -> list[str]:
    rules = load_rules(root)
    failures = validate_rule_graph(rules)
    source_root = root / "src"
    for path in sorted((source_root / "eng01").rglob("*.py")):
        relative = path.relative_to(source_root).with_suffix("")
        parts = list(relative.parts)
        is_package = parts[-1] == "__init__"
        if is_package:
            parts.pop()
        module = ".".join(parts)
        for error in check_source(path.read_text(encoding="utf-8-sig"), module, is_package, rules):
            failures.append(f"{path.relative_to(root)}: {error}")
    frontend = root / rules["frontend_root"]
    files = list((frontend / "src").rglob("*.ts")) + list((frontend / "src").rglob("*.tsx"))
    files += list(frontend.glob("*.ts"))
    for path in files:
        content = path.read_text(encoding="utf-8")
        pattern = r'''(?:from\s+|import\s*\(\s*|import\s+)["']([^"']+)["']'''
        for target in re.findall(pattern, content):
            violation = check_frontend_import(path, target, frontend)
            if violation:
                failures.append(f"{path.relative_to(root)}: {violation}: {target}")
    return failures


def main():
    root = Path.cwd()
    failures = check_project(root)
    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print("Architecture boundaries: PASS (Python imports and frontend source imports)")


if __name__ == "__main__":
    main()
