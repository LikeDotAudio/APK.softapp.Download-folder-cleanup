# Download folder cleanup

> 🧹 **Downloads tidier** — a Tkinter window that reorganises one folder in place into `ARCHIVE <timestamp>/`, sorted by extension, with an `undo_cleanup.sh` that reverses every move and a dry run that touches nothing. Nothing is deleted: a folder made redundant by a same-named `.zip` is archived too.

📚 **Wiki:** [Documentation/README.md](Documentation/README.md) — principles, architecture, delivery.

| Path | What it is |
|---|---|
| `clean download.py` | The tool: `CleanupApp` (the window) and `cleanup_downloads(dir, dry_run)` (the whole logic). |
| `test_clean_download.py` | 8 pytest tests on a temp tree: archive layout, redundant folders archived (configurable, never overwritten), the undo script restores everything, a dry run changes nothing. |

```bash
python3 "clean download.py"                 # the window (DRY RUN is the first press)
python3 -m pytest -q test_clean_download.py # 8 passed
```

* **Nested in**: MANAGEMENT.DataMigration (`.gitmodules`), as its own repository. Desktop tool: no bus, no port.
* **Remote Repository**: `https://github.com/LikeDotAudio/APK.softapp.Download-folder-cleanup.git`

<!-- wiki:smoke -->
**Smoke test** — ❌ FAIL 0/1 since 2026-10-30 22:43 EDT — [results](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)
<!-- /wiki:smoke -->
