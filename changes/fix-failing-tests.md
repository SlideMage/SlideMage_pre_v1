kind: fixed
reason: test_stray_windows_gui failed on develop: clicking slides in the Source view flashed small windows

FindBar (ui/workspace/source_editor.py) called close.setVisible(not permanent) before its row had a parent, so
every new slide editor showed its "Close (Esc)" button as a window of its own for a moment (since 4fa4ef7f, the
always-shown .bib find bar). The button is now only hidden for the permanent bar. Test:
tests/test_stray_windows_gui.py.

NEW:
- Clicking through slides in the Source view no longer flashes small empty windows.
