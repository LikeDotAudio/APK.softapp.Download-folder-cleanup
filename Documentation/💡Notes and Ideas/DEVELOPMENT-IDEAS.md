# Development ideas visible in the code

Roadmap items are only in the APK.audio `roadmap.htm`.

| Idea | Where | Reason |
|---|---|---|
| Preview, then act | `run_dry` enables the action button | A log after the action is only a report. |
| Make every change reversible | `undo_cleanup.sh`, `redundant_dir` | A move can be undone; a deletion cannot. |
| Keep logic reachable without a screen | `Stub` in the test | Continuous integration has no display. |
| One argument for policy | `redundant_dir` | The policy can change without new code. |
