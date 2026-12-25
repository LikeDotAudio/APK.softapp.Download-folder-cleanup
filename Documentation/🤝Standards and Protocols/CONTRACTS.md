# Contracts

The tool has no network, bus, port or environment variable.

| Contract | Detail | Kept by |
|---|---|---|
| Start | `python3 "clean download.py"`, no arguments; opens a 650x500 Tk window, folder field preset to `~/Downloads`; needs a display | `clean download.py:80-98, 320-323` |
| Function | `CleanupApp.cleanup_downloads(downloads_directory, dry_run=False, redundant_dir="Redundant Folders")`; uses only `self.log`, `self.undo`, `self.undo_file`, `self.dry_run` and `messagebox.showinfo` | `clean download.py:179` |
| Helpers | `unique_destination(path)`, `get_category(filename)` (extension lowercased; unknown gives `Others`); constants `CATEGORIES`, `REDUNDANT_DIR` | `clean download.py:38-76` |
| Archive layout | `ARCHIVE <YYYYmmddHHMMSS>/{PDFs, MD, Docs, Spreadsheets, Presentations, Images, Videos, Audio, Compressed, Executables, Code, Others, Archived Folders, Redundant Folders}` | `clean download.py:38-50, 192-194, 243-244, 270, 281-295` |
| Undo file | `ARCHIVE <ts>/undo_cleanup.sh`, bash, executable, one `mv` line for each move, flushed for each line | `clean download.py:122-131, 201-212` |
| Name clash | ` (2)`, ` (3)` appended; no overwrite | `clean download.py:57-66` |
| Tests | `python3 -m pytest -q test_clean_download.py` (8 tests; no display needed) | `test_clean_download.py:89-179` |
| Redundant folder | a top-level `<name>.zip` (extension in any case) beside a folder `<name>` | `clean download.py:230-260` |
| Skipped items | names that start with `"ARCHIVE "`; all other items, hidden files included, are moved | `clean download.py:272-277` |
| Permission change | owner write bit added to top-level items that are not writable; not in the undo file | `clean download.py:214-226` |

Limit: the undo lines put the paths in double quotes and do not escape them (`clean download.py:258, 291, 303`). A name that contains `"`, `$` or a backquote gives a wrong undo line, and `bash` can expand or run part of the name.

## Audit coverage

Read line by line: `clean download.py`, `test_clean_download.py`, `.gitignore`, `README.md`, this page. Not read: the other generated pages under `Documentation/` and the screenshots. The tests were not run.
