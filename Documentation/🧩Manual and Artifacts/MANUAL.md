# Manual: Download folder cleanup

This manual uses Simplified Technical English.

## Purpose

The tool puts the contents of one folder into a new archive folder inside it. It sorts files by extension. It deletes nothing.

## Before you start

- Install Python 3 with Tkinter.
- Use a computer with a screen.
- Close the programs that use files in the folder.

## Start

1. Open a terminal in this repository.
2. Run `python3 "clean download.py"`.

## Operate

1. Check the folder in "Select Folder". The default is your Downloads folder.
2. Press "Browse..." to choose a different folder.
3. Press "DRY RUN". The tool changes nothing.
4. Read the activity log.

CAUTION: The next step moves all items in the folder. Make sure that the folder is correct.

5. Press "Archive Folder Contents!". This button works only after a dry run.

CAUTION: If you change the folder after the dry run, do a new dry run first. The button stays active.

6. Read the message. It gives the name of the archive folder.

## Undo a run

1. Open the folder `ARCHIVE <timestamp>`.
2. Run `bash undo_cleanup.sh`.

## Screen

The picture shows a dry run on a temporary sample folder.

![Dry run](../%F0%9F%93%B8Shots/dry-run.png)

## Troubleshooting

| Problem | Cause | Action |
|---|---|---|
| "Please select a valid directory." | The path is not a folder. | Press "Browse...". |
| "An error occurred" in the log | A move failed. | Read the message. Run the undo script for the moves that were done. |
| The archive button is grey | No dry run happened. | Press "DRY RUN". |
| The dry run lists one folder two times | The dry run does not skip a redundant folder in step 2. | The real run moves it only one time. |

## Limits

- The undo script does not restore permissions that step 0 changed.
- The undo script is inside the archive folder. If you delete the archive, you delete the undo script.
- The tool skips items whose name starts with `ARCHIVE `.
- File names with quotation marks or `$` can break a line of the undo script.
