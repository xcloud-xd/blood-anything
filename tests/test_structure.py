"""Structure tests for blood-anything (clone/adaptation of rust-anything for Blood).

TDD: real test. May fail until mirrored skeleton exists.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Required mirror paths (rust-anything shape -> blood-anything for Blood language)
REQUIRED_PATHS = [
    # Skill surface (mirror rust-anything skill layout)
    "skills/blood-anything/SKILL.md",
    "skills/blood-anything/whole-app.md",
    "skills/blood-anything/new-app.md",
    "skills/blood-anything/languages/python.md",
    # Scripts / gates
    "scripts/check_structure.py",
    # Plans / decisions (source of truth)
    "docs/plan/00-master-plan.md",
    "docs/plan/quality-gates.md",
    "docs/decisions/ADR-0001-project-charter.md",
    # Tests / fixtures / cases / templates / ports (mirrored intent)
    "tests/test_structure.py",
    "fixtures/python/hello_cli/hello.py",
    "fixtures/python/hello_cli/README.md",
    "cases/README.md",
    "templates/MAP.md",
    "ports/README.md",
]


def test_required_mirror_paths_exist() -> None:
    missing = [p for p in REQUIRED_PATHS if not (REPO_ROOT / p).exists()]
    assert not missing, (
        "Missing required blood-anything mirror paths (clone/adaptation of "
        "rust-anything for Blood):\n" + "\n".join(f"- {p}" for p in missing)
    )
