kind: fixed
reason: docs/Code_Review_2026-11-24-v1.0.md D2: polling timers kept a laptop on battery awake while the window was minimized

The polling timers are now `ui.polling.PollTimer`s: a QTimer that pauses while every SlideMage window is minimized or the application is hidden, resumes with one immediate `timeout` when the window is back, and runs at three times its interval while `power_status.on_battery()` is True (only while the setting "Only on mains power" is on, as for background rendering; None counts as mains; the power state is read on resume and every two minutes while the window is seen, never per tick). Used by the switch's "running" check in `ai_route` (the watch while stopping keeps running, it reports the end of the work), the file and unsaved-state poll of `assistant_header` (also paused after 30 s without focus), the chip and status dialog refresh in `background_previews`, the project edit watch in `terminal/sync`, `PreviewPane._validation_poll`, and the project access check in `maintenance` (paused while hidden, never stretched; its message appears on return). Tests: tests/test_polling.py.

NEW: SlideMage no longer polls in the background while its window is minimized, and polls less often on battery power (if "Only on mains power" is on).
- While the window is minimized, SlideMage's background checks wait and catch up the moment you come back.
- On battery power the regular background checks run less often, which saves power on laptops.
