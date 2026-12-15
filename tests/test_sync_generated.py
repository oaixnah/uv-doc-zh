from pathlib import Path

from sync_upstream import load_generated_files, restore_pending_generated

CONFIG = {
    "providers": {
        "generated": {
            "files": {
                "cli": "reference/cli.md",
                "settings": "reference/settings.md",
            }
        }
    }
}


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_skip_generated_ignores_existing_directory(tmp_path):
    _write(tmp_path, "reference/cli.md", "new cli")
    generated, warnings, pending = load_generated_files(CONFIG, tmp_path, skip=True)
    assert generated == {}
    assert pending is True
    assert warnings


def test_partial_generated_marks_pending(tmp_path):
    _write(tmp_path, "reference/cli.md", "new cli")
    generated, _, pending = load_generated_files(CONFIG, tmp_path)
    assert set(generated) == {"reference/cli.md"}
    assert pending is True


def test_complete_generated_is_not_pending(tmp_path):
    _write(tmp_path, "reference/cli.md", "new cli")
    _write(tmp_path, "reference/settings.md", "new settings")
    generated, _, pending = load_generated_files(CONFIG, tmp_path)
    assert len(generated) == 2
    assert pending is False


def test_pending_restores_only_missing_generated_pages():
    old_docs = {
        "reference/cli.md": "old cli",
        "reference/settings.md": "old settings",
    }
    new_docs = {"reference/cli.md": "new cli"}
    restore_pending_generated(
        new_docs,
        old_docs,
        {"reference/cli.md", "reference/settings.md"},
        pending=True,
    )
    assert new_docs["reference/cli.md"] == "new cli"
    assert new_docs["reference/settings.md"] == "old settings"
