kind: fixed
reason: found checking B6 on the real project: a cache move refused with Access denied made SlideMage render the whole project again

The move of a project's three cache folders into `project_cache_dir()` (B6, `project.migrate_cache_root`) could fail, for example with "Access denied" when another SlideMage or a raster child held a file; the folder stayed where it was, but `preview_cache_dir`, `previews_cache_dir` and `render_store_cache_dir` handed out the new place anyway, so the app started an empty cache there and rendered everything again (the real project: 8.7 GB anew, the old 5.4 GB store orphaned, the move never tried again because the new folder now existed). Now `project._cache_folder` keeps a folder whose move failed in use where it is until a later start moves it (every start tries again until the marker is written), and an old folder found beside a new one that is in use, the leftover of such a failure, is removed. Tests: tests/test_cache_root.py.

NEW: SlideMage no longer renders a whole project again when its cache could not be moved to the new place.
- A cache folder that could not be moved stays in use where it is, and SlideMage moves it at a later start.
- The unused copy that earlier versions could leave behind is removed, which frees its disk space.
