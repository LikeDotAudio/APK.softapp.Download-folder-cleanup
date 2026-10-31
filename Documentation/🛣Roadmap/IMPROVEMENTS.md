# 🛣 Improvements — Download folder cleanup (from the 2026-10-30 architecture audit)

← [Roadmap](INDEX.md)

| # | Improvement | Category | Effort (S/M/L) | Evidence |
|---|---|---|---|---|
| 1 | Move a redundant expanded folder into the archive rather than deleting it, so `undo_cleanup.sh` covers the whole run — Needs owner: a behaviour decision | Change management | S | `cleanup_downloads` Step 1 `shutil.rmtree` |
