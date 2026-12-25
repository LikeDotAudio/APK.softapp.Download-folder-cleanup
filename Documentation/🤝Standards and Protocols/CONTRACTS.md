# Contracts

The tool has no network, bus, port or environment variable.

| Contract | Detail | Kept by |
|---|---|---|
| Start | `python3 "clean download.py"`, no arguments | `__main__` block |
| Function | `CleanupApp.cleanup_downloads(downloads_directory, dry_run=False, redundant_dir="Redundant Folders")` | `clean download.py` |
| Helpers | `unique_destination(path)`, `get_category(filename)` | `clean download.py` |
| Archive layout | `ARCHIVE <YYYYmmddHHMMSS>/{PDFs, MD, Docs, Spreadsheets, Presentations, Images, Videos, Audio, Compressed, Executables, Code, Others, Archived Folders, Redundant Folders}` | `CATEGORIES`, step 1 and 2 |
| Undo file | `ARCHIVE <ts>/undo_cleanup.sh`, bash, executable, one `mv` line for each move, flushed for each line | `CleanupApp.undo` |
| Name clash | ` (2)`, ` (3)` appended; no overwrite | `unique_destination` |
| Tests | `python3 -m pytest -q test_clean_download.py` (8 tests) | `test_clean_download.py` |
