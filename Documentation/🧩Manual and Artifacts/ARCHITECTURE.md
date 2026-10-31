# Architecture — Download folder cleanup

← [Wiki home](../README.md)

```text
cleanup_downloads(dir, dry_run)
  open ARCHIVE <timestamp>/undo_cleanup.sh       (not in a dry run)
  Step 0  make unwritable items writable          (not recorded)
  Step 1  a folder with a same-named .zip beside it → ARCHIVE …/Redundant Folders/<name>  (redundant_dir; one undo line)
  Step 2  move every other item into ARCHIVE …/<category>/ or Archived Folders/, one undo line each
          (no destination is ever overwritten: unique_destination appends " (2)", " (3)" …)
```

Categories are the `CATEGORIES` table (PDFs, MD, Docs, Spreadsheets, Presentations, Images, Videos, Audio,
Compressed, Executables, Code; anything else `Others`). The window (`CleanupApp`) is Tkinter; the logic touches
Tkinter only through `self.log` and `messagebox.showinfo`, which is why the tests can stub it without a display.
