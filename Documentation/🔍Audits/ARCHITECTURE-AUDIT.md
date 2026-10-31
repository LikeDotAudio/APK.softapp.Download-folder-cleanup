# 🔍 Architecture audit — Download folder cleanup (2026-10-30)

Audited against the APK.audio multi-repo architecture standard: coupling, boundaries, duplication, contracts.
← [Audits](INDEX.md) · Improvements: [🛣Roadmap/IMPROVEMENTS.md](../%F0%9F%9B%A3Roadmap/IMPROVEMENTS.md)

## Bounded context
A desktop tidier for one folder. `clean download.py` (~300 lines) and `test_clean_download.py`; sampled: both.

## Scorecard
| Category | Score (0–3) | Finding |
|---|---|---|
| Coupling & Cohesion | 3 | Standard library + Tkinter only; no reach into another repository, no bus |
| Boundary Integrity | 2 | The logic sits in a method of the window class; it is stubbed in tests rather than separated |
| Duplication Control | 3 | Nothing copied |
| Testing & Contracts | 3 | 6 tests on a temp tree, including the dry run and the undo script |
| Change management | 2 | Unversioned desktop tool; the destructive step is documented in the module header |

## Findings
1. **Good: dry run first, undo before the first act, one prompt per deletion.** See PRINCIPLES.
2. **The irreversible step.** Step 1 deletes a folder whose `.zip` sits beside it; the undo script cannot restore it. Moving such a folder into the archive instead of deleting it would make the whole run reversible — an owner's call on behaviour (Needs owner: decide).
3. **Logic inside the window class — kept by design.** `CleanupApp.cleanup_downloads` holds the whole logic but reaches Tkinter only via `self.log` and `messagebox.askyesno`, so the tests drive every path with a two-member stub and no display; lifting it out would add a second interface for a one-window tool and buy no test it lacks.
