kind: fixed
reason: pre-1.0 code review B3 and A9, background work through one helper

One-shot background work now runs through `ui.background.run_in_background`: the start-up checks in `workspace/maintenance.py` (project access, app update, plugin catalogue, plugin updates and installs, theme and citation updates, render sweeps), the header sync in `workspace/window.py`, the theme sample and its colour probe, the terminal's disk-change scan, the command palette's text search, `ai.chat` requests and the Presenter's update check and download. An error of any type reaches `done`, is logged and still sends the result signal, where before it ended the thread silently and the signal never came. The `except RuntimeError: pass` workarounds for a closed window are gone (the helper drops `done` when its parent window is destroyed). `PresenterStartWindow.present` no longer swallows an exception of `present_pdf_file()` in a `finally` that returned: it logs it, and the window comes back or the waiting update quits the app. Left as they were: the compile controller's worker, the illustration render queue of the Images page, the step render queue, the render scheduler, the watchdog thread of `ai/tools/previews.py` (no Qt context). New tests: `tests/test_background_threads.py`.

NEW: Background checks and the Presenter no longer fail silently.
- A failing update, plugin or project-folder check is logged instead of being lost.
- A crash while presenting no longer stops the Presenter from coming back or from installing a waiting update.
