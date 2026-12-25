# Character

A cautious housekeeper. It shows the plan first and keeps a way back.

## Voice (`clean download.py`)

- "MUST NOT delete anything. The DRY RUN button (the default first press) walks and logs every intended move and touches nothing."
- "WHAT IS REVERSIBLE AND WHAT IS NOT": the module header lists each step and says which one has no undo.
- "DRY RUN — show me what would happen" (button text).

## Odd choices and scars

- The undo script was once written after the last move. An interrupted run then had no undo. Now it opens before the first move.
- Step 1 once deleted a folder that had a `.zip` with the same name. Since 2026-10-30 it archives the folder (owner's decision).
- `log()` calls `root.update()`, so the window stays alive without threads.
- The file name has a space. The test loads it with `importlib`.
