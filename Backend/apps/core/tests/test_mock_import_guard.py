"""Keep fixture mocks out of production modules except via the service registry."""

import ast
from pathlib import Path


def test_non_test_modules_do_not_import_mocks_or_read_mock_fixtures():
    backend_root = Path(__file__).resolve().parents[3]
    violations = []
    for path in backend_root.rglob("*.py"):
        relative = path.relative_to(backend_root)
        if "tests" in relative.parts or relative.parts[:3] == (
            "apps",
            "contracts",
            "mocks",
        ):
            continue
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            module = None
            if isinstance(node, ast.Import):
                module = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                module = [node.module or ""]
            if module and any(
                name == "apps.contracts.mocks"
                or name.startswith("apps.contracts.mocks.")
                for name in module
            ):
                violations.append(f"{relative}: imports {module}")
        if "mentor_script.json" in source or "artifacts.json" in source:
            violations.append(f"{relative}: references mock JSON fixture")

    assert not violations, "\n".join(violations)
