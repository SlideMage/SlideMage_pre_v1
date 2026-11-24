kind: fixed
reason: issue #85: a folder update moved a project inside the program folder to "<folder>.old", and the next start deleted it

updater.stage_folder_update() refuses while a project (a folder with slide_ids.csv, not counting the bundled
example in the program's own _internal folder) lies in the install folder or in
the "<folder>.old" an earlier update left; SlideMage and SlideMage Presenter both stage through it, so the swap helper
never moves a project and never deletes a leftover folder that holds one. updater.remove_leftover_folder() keeps a
"<folder>.old" that holds projects, logs it and returns them; the main window then names them in a warning. New tests
in tests/test_updater_folder.py.

NEW: Updates no longer move or delete projects stored inside the SlideMage folder.
- An update refuses to start while a project lies inside the program folder, and says which projects to move.
- A project an earlier update moved into the old program folder is kept there, and SlideMage tells you where it is.
