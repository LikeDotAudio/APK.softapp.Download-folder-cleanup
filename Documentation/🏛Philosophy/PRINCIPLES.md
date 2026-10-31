# Principles — Download folder cleanup

← [Wiki home](../README.md)

| Principle | Kept by | Where it breaks |
|---|---|---|
| **Preview before change.** The dry run walks and logs every move and deletion and touches nothing; "Clean Folder!" is disabled until a dry run has happened. | `cleanup_downloads(dry_run=True)`; `CleanupApp.dry_btn` / `clean_btn`; test `test_dry_run_changes_nothing` | — |
| **The undo exists before the first destructive act.** `undo_cleanup.sh` is opened first and flushed per line. | `CleanupApp.undo`; the undo-file block in `cleanup_downloads` | the undo lives inside the archive it undoes |
| **One consent per irreversible act.** Each redundant-folder delete asks on its own. | `messagebox.askyesno` in Step 1 | Step 1's delete is not covered by the undo script (it says so in the prompt and the script) |
