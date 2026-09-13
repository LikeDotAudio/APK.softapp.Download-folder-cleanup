# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""The cleanup runs against a temp directory and the result is asserted.

`test_downloads/` was a folder of sample files with nothing that ran against it,
which is a fixture only in the sense that it is named like one. These tests build
their own tree, run `cleanup_downloads` on it, and check the three things the tool
promises: the archive layout, the undo script, and that a dry run changes nothing.

The GUI is stubbed rather than driven. `CleanupApp.cleanup_downloads` is the whole
logic and it touches Tkinter only through `self.log` and `messagebox.askyesno`, so
a stub with those two members exercises every path without a display -- which
matters, because there is no display on a CI runner.
"""
import os
import zipfile
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def load_module():
    """Import `clean download.py`. The space in the filename is why this is not
    a plain `import` -- the module is named after the thing it does, and renaming
    it would break the launcher that opens it."""
    specification = importlib.util.spec_from_file_location(
        "clean_download", HERE / "clean download.py")
    mod = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(mod)
    return mod


class Stub:
    """Everything `cleanup_downloads` reaches on `self`, and nothing else.

    `undo` is copied off the real class rather than reimplemented: a stub that
    reimplements the thing under test proves the stub.
    """

    def __init__(self, mod):
        self.lines = []
        self.dry_run = False
        self.undo_file = None
        self.undo = lambda line: mod.CleanupApp.undo(self, line)

    def log(self, message):
        self.lines.append(message)


@pytest.fixture()
def mod(monkeypatch):
    m = load_module()
    return m


def make_tree(root: Path, with_redundant_zip=True):
    (root / "notes.md").write_text("hello")
    (root / "sheet.csv").write_text("a,b")
    (root / "photo.png").write_bytes(b"\x89PNG")
    (root / "loose folder").mkdir()
    (root / "loose folder" / "inner.txt").write_text("x")
    if with_redundant_zip:
        expanded = root / "bundle"
        expanded.mkdir()
        (expanded / "one.txt").write_text("1")
        (expanded / "two.txt").write_text("2")
        with zipfile.ZipFile(root / "bundle.zip", "w") as z:
            z.write(expanded / "one.txt", "one.txt")
            z.write(expanded / "two.txt", "two.txt")


def run(mod, root: Path, *, dry_run=False, answer=True, monkeypatch=None):
    app = Stub(mod)
    monkeypatch.setattr(mod.messagebox, "askyesno", lambda *a, **k: answer)
    monkeypatch.setattr(mod.messagebox, "showinfo", lambda *a, **k: None)
    mod.CleanupApp.cleanup_downloads(app, str(root), dry_run=dry_run)
    return app


def archive_of(root: Path) -> Path:
    archives = [d for d in root.iterdir() if d.name.startswith("ARCHIVE ")]
    assert len(archives) == 1, f"expected one archive, got {archives}"
    return archives[0]


def test_files_land_in_their_categories(mod, tmp_path, monkeypatch):
    make_tree(tmp_path, with_redundant_zip=False)
    run(mod, tmp_path, monkeypatch=monkeypatch)

    arch = archive_of(tmp_path)
    assert (arch / "MD" / "notes.md").is_file()
    assert (arch / "Spreadsheets" / "sheet.csv").is_file()
    assert (arch / "Images" / "photo.png").is_file()
    assert (arch / "Archived Folders" / "loose folder" / "inner.txt").is_file()
    # and nothing is left loose at the top
    assert sorted(p.name for p in tmp_path.iterdir()) == [arch.name]


def test_the_undo_script_names_every_move(mod, tmp_path, monkeypatch):
    make_tree(tmp_path, with_redundant_zip=False)
    run(mod, tmp_path, monkeypatch=monkeypatch)

    undo = archive_of(tmp_path) / "undo_cleanup.sh"
    assert undo.is_file(), "the undo script is the tool's only safety net"
    text = undo.read_text()
    assert text.startswith("#!/bin/bash")
    for name in ("notes.md", "sheet.csv", "photo.png", "loose folder"):
        assert name in text, f"{name} has no undo line"
    assert os.access(undo, os.X_OK), "the undo script must be executable"


def test_a_refused_deletion_keeps_the_folder(mod, tmp_path, monkeypatch):
    make_tree(tmp_path)
    run(mod, tmp_path, answer=False, monkeypatch=monkeypatch)

    # Answering no to the prompt must leave the folder alone. It is then moved
    # like any other folder rather than deleted.
    arch = archive_of(tmp_path)
    assert (arch / "Archived Folders" / "bundle").is_dir()
    assert "KEPT" in (arch / "undo_cleanup.sh").read_text()


def test_an_accepted_deletion_is_recorded_in_the_undo(mod, tmp_path, monkeypatch):
    make_tree(tmp_path)
    run(mod, tmp_path, answer=True, monkeypatch=monkeypatch)

    arch = archive_of(tmp_path)
    assert not (tmp_path / "bundle").exists()
    assert not (arch / "Archived Folders" / "bundle").exists()
    text = (arch / "undo_cleanup.sh").read_text()
    assert "REDUNDANT FOLDER DELETED" in text
    assert "unzip" in text, "the undo must say the one thing it cannot do for you"


def test_dry_run_changes_nothing(mod, tmp_path, monkeypatch):
    make_tree(tmp_path)
    before = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*"))

    app = run(mod, tmp_path, dry_run=True, monkeypatch=monkeypatch)

    after = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*"))
    assert before == after, "a dry run wrote to the disk"
    assert any("WOULD DELETE" in line for line in app.lines)
    assert any("WOULD move" in line for line in app.lines)


def test_dry_run_never_asks(mod, tmp_path, monkeypatch):
    make_tree(tmp_path)

    def explode(*a, **k):
        raise AssertionError("a dry run must not prompt for a deletion")

    monkeypatch.setattr(mod.messagebox, "askyesno", explode)
    monkeypatch.setattr(mod.messagebox, "showinfo", lambda *a, **k: None)
    app = Stub(mod)
    mod.CleanupApp.cleanup_downloads(app, str(tmp_path), dry_run=True)
