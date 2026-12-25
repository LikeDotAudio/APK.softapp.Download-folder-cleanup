# Principles — Download folder cleanup

← [Wiki home](../README.md)

| Principle | Kept by | Where it breaks |
|---|---|---|
| **Preview before change.** The dry run walks and logs every move and deletion and touches nothing; "Clean Folder!" is disabled until a dry run has happened. | `cleanup_downloads(dry_run=True)`; `CleanupApp.dry_btn` / `clean_btn`; test `test_dry_run_changes_nothing` | the dry run lists a redundant folder two times (step 1 and step 2); a changed folder path does not disable the button |
| **Nothing is deleted; every move is undoable.** A folder made redundant by a same-named `.zip` is archived into `ARCHIVE <ts>/Redundant Folders/` (configurable `redundant_dir`), and `undo_cleanup.sh` gets a line for it like every other move. | Step 1 of `cleanup_downloads`; tests `test_a_redundant_folder_is_archived_not_deleted`, `test_the_undo_script_restores_everything` | Step 0's chmod is not recorded |
| **Never overwrite.** Every destination goes through `unique_destination` (`name (2)`, `name (3)`, …). | `unique_destination`; test `test_archiving_never_overwrites` | — |
| **The undo exists before the first move.** `undo_cleanup.sh` is opened first and flushed per line. | `CleanupApp.undo`; the undo-file block in `cleanup_downloads` | the undo lives inside the archive it undoes |
