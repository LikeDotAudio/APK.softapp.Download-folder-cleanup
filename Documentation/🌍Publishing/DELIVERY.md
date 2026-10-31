# Delivery — Download folder cleanup

← [Wiki home](../README.md)

- **Repository**: `https://github.com/LikeDotAudio/APK.softapp.Download-folder-cleanup.git`, nested in
  MANAGEMENT.DataMigration at `Download folder cleanup/`.
- **Build**: none (Python 3.12, Tkinter). **Lands**: nowhere but a checkout — the root `.dockerignore` drops every
  Softapps `*.py` (PLAN-3422.01), so it reaches no image. Run it on the machine whose folder it tidies.
- **Tested**: `python3 -m pytest -q test_clean_download.py` — 6 passed (2026-10-30); `.apk.scripts/smoke.py` checks
  that HEAD is pushed.

## Delivered from the 2026-10-30 audit

- **CC-06 wiki (from the SDK/contracts audit)** — the repository had no wiki; `Documentation/` lanes added by `.apk.scripts/wiki.py`, with this delivery page, principles, architecture, an audit and a root README.
