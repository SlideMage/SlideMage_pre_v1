kind: fixed
reason: direct request: finding B6 of the pre-1.0 code review

NEW: A project's cached previews and renders are kept in one folder.
- Page images, previews and renders of a project now sit together in one folder of the cache folder, so clearing or pruning a project's caches is one step.
- Existing caches are moved over once, without rendering again; if a move fails, the old folder stays and the project opens as usual.

Each project's rebuildable caches now live under `cache_dir()/projects/<project id>/` (project.project_cache_dir), with `page-images/`, `previews/` (TikZ pictures, PDF render cache, maintenance lock) and `render-store/` as subfolders; every user gets its path from that function. The first use of a project moves the three folders of earlier versions (`preview-cache/<id>/page-images`, `previews/<id>`, `render-store/<id>`) there, and writes a marker so later starts only check for it. A new place that already exists, or a move that fails, leaves the old folder in place and logs it. The old `render-results` folder is removed during that move, so the render store no longer deletes it on every start. Housekeeping's pruning of forgotten projects removes a whole project root at once and still finds render stores left in the old `render-store/` folder.
