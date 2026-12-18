import runpy
from pathlib import Path

import pytest

from scripts.build_docs import generate


@pytest.fixture
def inventory(tmp_path):
    (tmp_path / "models").mkdir()
    (tmp_path / "investigations").mkdir()
    return tmp_path


def test_discovery_and_removal(inventory):
    models = inventory / "models"
    home = inventory / "index.md"
    model = models / "Example.md"
    model.write_text("# Example\n\n## Rankings\n")
    generate(inventory)
    assert "No active listings." in home.read_text()
    model.write_text(
        "## Rankings\n"
        "| Test | Example | A | — | — | — | [Check VIN](#notes) | [Seller](https://example.com) | — | 81* |\n"
        "## Notes\n"
    )
    generate(inventory)
    assert "models/Example.md#notes" in home.read_text()
    assert "81*" in home.read_text()
    model.unlink()
    generate(inventory)
    assert "Example" not in home.read_text()


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ("duplicate", "Duplicate inventory"),
        ("order", "Invalid score"),
        ("link", "Incorrect report link"),
    ],
)
def test_invalid_inventory(inventory, change, error):
    rows = ["## Rankings"]
    for i in range(2):
        vin = "TEST0" if change == "duplicate" else f"TEST{i}"
        score = 50 + i if change == "order" else 50
        report = inventory / "investigations" / f"{vin}.md"
        report.write_text(
            "# Test\n" + ("" if change == "link" else "[Example](../models/Example.md)")
        )
        rows.append(
            f"| Test | Example | A | {vin} | — | — | [Pass](../investigations/{vin}.md) | — | — | {score} |"
        )
    (inventory / "models/Example.md").write_text("\n".join(rows))
    with pytest.raises(ValueError, match=error):
        generate(inventory)


def test_real_inventory():
    runpy.run_path("scripts/build_docs.py", run_name="__main__")
    index = Path("docs/investigations/index.md").read_text()
    reports = set(Path("docs/investigations").glob("*.md")) - {
        Path("docs/investigations/index.md")
    }
    for report in reports:
        assert index.count(f"]({report.name})") == 1
    home = Path("docs/index.md").read_text()
    active, archived = home.split("## Archive")
    assert active.count("\n| **") == index.count(" · Rankings\n")
    assert archived.count("\n| **") == index.count(" · Archive\n")
