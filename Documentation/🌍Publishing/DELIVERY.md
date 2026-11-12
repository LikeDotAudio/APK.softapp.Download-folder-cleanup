# Delivery — Download folder cleanup

← [Wiki home](../README.md)

- **Repository**: `https://github.com/LikeDotAudio/APK.softapp.Download-folder-cleanup.git`, nested in
  MANAGEMENT.DataMigration at `Download folder cleanup/`.
- **Build**: none (Python 3.12, Tkinter). **Lands**: nowhere but a checkout — the root `.dockerignore` drops every
  Softapps `*.py` (PLAN-3422.01), so it reaches no image. Run it on the machine whose folder it tidies.
- **Tested**: `python3 -m pytest -q test_clean_download.py` — 8 passed (2026-10-30); `.apk.scripts/smoke.py` checks
  that HEAD is pushed.

## Delivered from the 2026-10-30 audit

- **CC-06 wiki (from the SDK/contracts audit)** — the repository had no wiki; `Documentation/` lanes added by `.apk.scripts/wiki.py`, with this delivery page, principles, architecture, an audit and a root README.
- **Logic inside the window class** — Kept by design: the logic touches Tkinter only through `self.log` and `messagebox.showinfo`, which the tests stub, so every path is tested without a display (see the audit).
- **Step 1 archives, never deletes (owner's decision)** — a folder with a same-named `.zip` beside it now moves into `ARCHIVE <ts>/Redundant Folders/` (`redundant_dir`, configurable) with an undo line, instead of `shutil.rmtree`; every destination goes through `unique_destination` so nothing is overwritten; the delete prompt and `remove_readonly` are gone and the button reads "Archive Folder Contents!". Verified by 8 pytest tests, including running the generated undo script and finding the tree restored.

## Delivered 2026-11-01 – 2026-11-12

From this repository's own commits (the commit message is the record):

- docs: align roadmap wording with monorepo roadmap.htm (`a49a59c`)
- wiki: lanes, README and smoke result refreshed (wiki.py + smoke.py) (`01fa1fe`)

## Releases
- **Released `2.0.0`, tag `v2.0.0`** (2026-11-01, ROAD-3452, the owner's V2) — no SDK pin; every manifest says 2.0.0; GitHub release `v2.0.0`.
